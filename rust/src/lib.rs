#![forbid(unsafe_code)]

use std::collections::BTreeMap;

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\x08' => out.push_str("\\b"),
                '\x0c' => out.push_str("\\f"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    pub fn parse_json(input: &str) -> Result<JsonValue, String> {
        let mut parser = Parser {
            bytes: input.as_bytes(),
            pos: 0,
        };
        let val = parser.parse_value()?;
        parser.skip_ws();
        if parser.pos != parser.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&self) -> Option<u8> {
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            self.skip_ws();
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                _ => Err("Unexpected token in JSON".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid bool".to_string())
            }
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.peek() == Some(b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.pos += 1;
                } else if matches!(b, b'.' | b'e' | b'E') {
                    is_float = true;
                    self.pos += 1;
                } else if matches!(b, b'+' | b'-') && self.pos > start {
                    let prev = self.bytes[self.pos - 1];
                    if matches!(prev, b'e' | b'E') {
                        self.pos += 1;
                    } else {
                        break;
                    }
                } else {
                    break;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|e| e.to_string())?;
            if !is_float {
                if let Ok(i) = s.parse::<i64>() {
                    return Ok(JsonValue::Int(i));
                }
            }
            let n: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
            if !n.is_finite() {
                return Err(format!("Non-finite number: {s}"));
            }
            Ok(JsonValue::Float(n))
        }

        fn read_hex4(&mut self) -> Result<u16, String> {
            if self.pos + 4 > self.bytes.len() {
                return Err("Invalid \\u escape".to_string());
            }
            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                .map_err(|e| e.to_string())?;
            let code = u16::from_str_radix(hex, 16).map_err(|e| e.to_string())?;
            self.pos += 4;
            Ok(code)
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.peek() != Some(b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                self.pos += 1;
                if b == b'"' {
                    return Ok(out);
                }
                if b == b'\\' {
                    if self.pos >= self.bytes.len() {
                        return Err("Unterminated escape".to_string());
                    }
                    let esc = self.bytes[self.pos];
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\x08'),
                        b'f' => out.push('\x0c'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            let code = self.read_hex4()?;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.bytes[self.pos..].starts_with(b"\\u") {
                                    self.pos += 2;
                                    let low = self.read_hex4()?;
                                    if !(0xDC00..=0xDFFF).contains(&low) {
                                        return Err("Invalid UTF-16 surrogate pair".to_string());
                                    }
                                    let combined = 0x10000
                                        + (((code as u32 - 0xD800) << 10)
                                            | (low as u32 - 0xDC00));
                                    let ch = char::from_u32(combined)
                                        .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                    out.push(ch);
                                } else {
                                    return Err("Unpaired high surrogate".to_string());
                                }
                            } else {
                                let ch = char::from_u32(code as u32)
                                    .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                out.push(ch);
                            }
                        }
                        _ => return Err("Unsupported escape".to_string()),
                    }
                } else {
                    let start = self.pos - 1;
                    while self.pos < self.bytes.len() && self.bytes[self.pos] >= 0x80 {
                        self.pos += 1;
                    }
                    let slice = std::str::from_utf8(&self.bytes[start..self.pos])
                        .map_err(|e| e.to_string())?;
                    out.push_str(slice);
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            self.skip_ws();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']'".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            self.skip_ws();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                self.skip_ws();
                let key = self.parse_string()?;
                self.skip_ws();
                if self.peek() != Some(b':') {
                    return Err("Expected ':'".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}'".to_string()),
                }
            }
        }
    }
}

fn round4(v: f64) -> f64 {
    (v * 10000.0).round() / 10000.0
}

pub mod dichotomy_filter {
    use std::collections::BTreeMap;

    use super::round4;
    use crate::json::JsonValue;

    const CONTROLLABLE_CUES: &[&str] = &[
        "my ",
        "i can",
        "i will",
        "write ",
        "test ",
        "refactor ",
        "ship ",
        "schedule ",
        "prepare ",
        "decide ",
        "review ",
        "build ",
        "fix ",
        "deploy ",
        "measure ",
        "ask ",
        "document ",
    ];

    const EXTERNAL_CUES: &[&str] = &[
        "market",
        "competitor",
        "weather",
        "they think",
        "their reaction",
        "stock price",
        "macro",
        "past mistake",
        "already happened",
        "cannot control",
        "out of my hands",
        "other team",
        "rumor",
        "algorithm change",
    ];

    pub fn handle_filter_dichotomy_of_control(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let items = payload
            .get("items")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "Missing 'items' array".to_string())?;

        let mut controllable_count: i64 = 0;
        let mut external_count: i64 = 0;
        let mut mixed_count: i64 = 0;
        let mut next_actions: Vec<JsonValue> = Vec::new();
        let mut classified: Vec<JsonValue> = Vec::with_capacity(items.len());

        for (idx, raw) in items.iter().enumerate() {
            let (item_id, text) = if let Some(obj) = raw.as_object() {
                let iid = obj
                    .get("item_id")
                    .and_then(|v| v.as_str())
                    .map(|s| s.trim().to_string())
                    .filter(|s| !s.is_empty())
                    .unwrap_or_else(|| format!("item-{idx}"));
                let txt = obj
                    .get("text")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                (iid, txt)
            } else if let Some(s) = raw.as_str() {
                (format!("item-{idx}"), s.trim().to_string())
            } else {
                return Err(format!("Item at index {idx} must be string or object"));
            };

            let lower = text.to_lowercase();
            let c_hits = CONTROLLABLE_CUES.iter().filter(|&&c| lower.contains(c)).count();
            let e_hits = EXTERNAL_CUES.iter().filter(|&&e| lower.contains(e)).count();

            let snippet: String = text.chars().take(80).collect();
            let (category, actionable, next_action) = if e_hits > c_hits {
                external_count += 1;
                (
                    "external_indifferent",
                    false,
                    "Release attachment and redirect effort to controllable preparation.".to_string(),
                )
            } else if c_hits > 0 {
                controllable_count += 1;
                let act = format!("Execute minimal controllable step: {snippet}");
                next_actions.push(JsonValue::Str(act.clone()));
                ("controllable_agency", true, act)
            } else {
                mixed_count += 1;
                let act = format!("Isolate controllable response within: {snippet}");
                next_actions.push(JsonValue::Str(act.clone()));
                ("mixed_reframe", true, act)
            };

            let mut entry = BTreeMap::new();
            entry.insert("item_id".to_string(), JsonValue::Str(item_id));
            entry.insert("category".to_string(), JsonValue::Str(category.to_string()));
            entry.insert("actionable".to_string(), JsonValue::Bool(actionable));
            entry.insert("next_action".to_string(), JsonValue::Str(next_action));
            classified.push(JsonValue::Object(entry));
        }

        let total = items.len() as i64;
        let agency_ratio = if total == 0 {
            1.0
        } else {
            round4((controllable_count + mixed_count) as f64 / total as f64)
        };
        let status = if external_count == 0 {
            "focused"
        } else {
            "filtered"
        };

        let mut res = BTreeMap::new();
        res.insert("total_items".to_string(), JsonValue::Int(total));
        res.insert("controllable_count".to_string(), JsonValue::Int(controllable_count));
        res.insert("external_count".to_string(), JsonValue::Int(external_count));
        res.insert("mixed_count".to_string(), JsonValue::Int(mixed_count));
        res.insert("agency_ratio".to_string(), JsonValue::Float(agency_ratio));
        res.insert("next_actions".to_string(), JsonValue::Array(next_actions));
        res.insert("classified".to_string(), JsonValue::Array(classified));
        res.insert("status".to_string(), JsonValue::Str(status.to_string()));
        Ok(JsonValue::Object(res))
    }
}

pub mod emotional_breaker {
    use std::collections::BTreeMap;

    use crate::json::JsonValue;

    #[derive(Clone, Copy, PartialEq, Eq)]
    enum State {
        Closed,
        Open,
        HalfOpen,
    }

    impl State {
        fn as_str(self) -> &'static str {
            match self {
                State::Closed => "closed",
                State::Open => "open",
                State::HalfOpen => "half_open",
            }
        }
    }

    pub fn handle_step_emotional_circuit_breaker(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let events = payload
            .get("events")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "Missing 'events' array".to_string())?;
        let failure_threshold = payload
            .get("failure_threshold")
            .and_then(|v| v.as_i64())
            .unwrap_or(3)
            .max(1);
        let cooldown_steps = payload
            .get("cooldown_steps")
            .and_then(|v| v.as_i64())
            .unwrap_or(2)
            .max(1);
        let recovery_required = payload
            .get("recovery_probes_required")
            .and_then(|v| v.as_i64())
            .unwrap_or(2)
            .max(1);

        let mut state = State::Closed;
        let mut stressor_streak: i64 = 0;
        let mut cooldown_remaining: i64 = 0;
        let mut recovery_streak: i64 = 0;
        let mut trip_count: i64 = 0;
        let mut stressor_count: i64 = 0;
        let mut recovery_count: i64 = 0;
        let mut history: Vec<JsonValue> = Vec::with_capacity(events.len());

        for (idx, raw) in events.iter().enumerate() {
            let is_stressor = if let Some(obj) = raw.as_object() {
                if let Some(b) = obj.get("stressor").and_then(|v| v.as_bool()) {
                    b
                } else {
                    obj.get("kind")
                        .and_then(|v| v.as_str())
                        .map(|s| s.trim().eq_ignore_ascii_case("stressor"))
                        .unwrap_or(false)
                }
            } else if let Some(b) = raw.as_bool() {
                b
            } else {
                return Err(format!("Event at index {idx} must be bool or object"));
            };

            if is_stressor {
                stressor_count += 1;
            } else {
                recovery_count += 1;
            }

            match state {
                State::Closed => {
                    if is_stressor {
                        stressor_streak += 1;
                        if stressor_streak >= failure_threshold {
                            state = State::Open;
                            cooldown_remaining = cooldown_steps;
                            trip_count += 1;
                        }
                    } else {
                        stressor_streak = 0;
                    }
                }
                State::Open => {
                    if is_stressor {
                        cooldown_remaining = cooldown_steps;
                    } else {
                        cooldown_remaining = (cooldown_remaining - 1).max(0);
                        if cooldown_remaining == 0 {
                            state = State::HalfOpen;
                            recovery_streak = 0;
                        }
                    }
                }
                State::HalfOpen => {
                    if is_stressor {
                        state = State::Open;
                        cooldown_remaining = cooldown_steps;
                        recovery_streak = 0;
                        trip_count += 1;
                    } else {
                        recovery_streak += 1;
                        if recovery_streak >= recovery_required {
                            state = State::Closed;
                            stressor_streak = 0;
                            recovery_streak = 0;
                        }
                    }
                }
            }
            history.push(JsonValue::Str(state.as_str().to_string()));
        }

        let status = if state == State::Closed {
            "resilient"
        } else {
            "protected"
        };

        let mut res = BTreeMap::new();
        res.insert("event_count".to_string(), JsonValue::Int(events.len() as i64));
        res.insert("final_state".to_string(), JsonValue::Str(state.as_str().to_string()));
        res.insert("trip_count".to_string(), JsonValue::Int(trip_count));
        res.insert("stressor_count".to_string(), JsonValue::Int(stressor_count));
        res.insert("recovery_count".to_string(), JsonValue::Int(recovery_count));
        res.insert("cooldown_remaining".to_string(), JsonValue::Int(cooldown_remaining));
        res.insert("history".to_string(), JsonValue::Array(history));
        res.insert("status".to_string(), JsonValue::Str(status.to_string()));
        Ok(JsonValue::Object(res))
    }
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(true));
    map.insert("result".to_string(), result);
    JsonValue::Object(map)
}

pub fn err_response(msg: &str) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(false));
    map.insert("error".to_string(), JsonValue::Str(msg.to_string()));
    JsonValue::Object(map)
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(obj) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = obj.get("op").and_then(|v| v.as_str()) else {
        return err_response("Missing string field 'op'");
    };
    let empty = BTreeMap::new();
    let payload = obj
        .get("payload")
        .and_then(|v| v.as_object())
        .unwrap_or(&empty);

    match op {
        "ping" => {
            let mut res = BTreeMap::new();
            res.insert(
                "worker".to_string(),
                JsonValue::Str("aurelius-stoic-worker".to_string()),
            );
            res.insert(
                "version".to_string(),
                JsonValue::Str(env!("CARGO_PKG_VERSION").to_string()),
            );
            res.insert("forbid_unsafe".to_string(), JsonValue::Bool(true));
            ok_response(JsonValue::Object(res))
        }
        "filter_dichotomy_of_control" => {
            match dichotomy_filter::handle_filter_dichotomy_of_control(payload) {
                Ok(val) => ok_response(val),
                Err(e) => err_response(&e),
            }
        }
        "step_emotional_circuit_breaker" => {
            match emotional_breaker::handle_step_emotional_circuit_breaker(payload) {
                Ok(val) => ok_response(val),
                Err(e) => err_response(&e),
            }
        }
        _ => err_response(&format!("Unknown op '{op}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_filter_dichotomy_of_control() {
        let req = json::parse_json(
            r#"{"op":"filter_dichotomy_of_control","payload":{"items":["Write unit tests for parser","Worry about competitor market reaction"]}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("controllable_count").and_then(|v| v.as_i64()), Some(1));
        assert_eq!(res.get("external_count").and_then(|v| v.as_i64()), Some(1));
    }

    #[test]
    fn test_step_emotional_circuit_breaker() {
        let req = json::parse_json(
            r#"{"op":"step_emotional_circuit_breaker","payload":{"events":[true,true,true,false,false,false,false],"failure_threshold":3,"cooldown_steps":2,"recovery_probes_required":2}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("trip_count").and_then(|v| v.as_i64()), Some(1));
        assert_eq!(res.get("final_state").and_then(|v| v.as_str()), Some("closed"));
    }
}
