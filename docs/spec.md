# stoic-gate Specification

## 1. Overview

`stoic-gate` provides two deterministic primitives for operational triage and agentic control loops:

1. **Dichotomy of Control Filter (`filter_dichotomy_of_control`)**: Separates controllable engineering actions from external indifferents and extracts minimal controllable next actions.
2. **Emotional Circuit Breaker (`step_emotional_circuit_breaker`)**: A deterministic `closed -> open -> half_open -> closed` state machine that trips into a protective cooldown when consecutive stressor events exceed `failure_threshold`, and requires `recovery_probes_required` non-stressor steps in `half_open` before closing.

## 2. Dichotomy of Control Filter

- **Input**: Sequence of strings or mappings (`{"item_id": ..., "text": ...}`).
- **Classification**:
  - Counts matches against controllable agency cues (`my `, `i can`, `i will`, `write `, `test `, `refactor `, `ship `, `schedule `, `prepare `, `decide `, `review `, `build `, `fix `, `deploy `, `measure `, `ask `, `document `) and external cues (`market`, `competitor`, `weather`, `they think`, `their reaction`, `stock price`, `macro`, `past mistake`, `already happened`, `cannot control`, `out of my hands`, `other team`, `rumor`, `algorithm change`).
  - `external_hits > controllable_hits` -> `external_indifferent` (`actionable: false`).
  - `controllable_hits > 0` -> `controllable_agency` (`actionable: true`).
  - Otherwise -> `mixed_reframe` (`actionable: true`).
- **Metrics**:
  - `agency_ratio`: `(controllable_count + mixed_count) / total_items` (rounded to 4 decimals; `1.0` when empty).
  - `status`: `"focused"` if `external_count == 0`, else `"filtered"`.

## 3. Emotional Circuit Breaker

- **Input**: Sequence of booleans (`True` = stressor, `False` = recovery) or mappings (`{"stressor": bool}` or `{"kind": "stressor"}`).
- **Parameters**:
  - `failure_threshold` (`>= 1`, default `3`): Consecutive stressors in `closed` required to trip to `open`.
  - `cooldown_steps` (`>= 1`, default `2`): Non-stressor steps in `open` required to transition to `half_open`. Any stressor in `open` resets `cooldown_remaining` to `cooldown_steps`.
  - `recovery_probes_required` (`>= 1`, default `2`): Consecutive non-stressor steps in `half_open` required to return to `closed`. Any stressor in `half_open` immediately re-trips to `open`.
- **Output**: `event_count`, `final_state`, `trip_count`, `stressor_count`, `recovery_count`, `cooldown_remaining`, `history`, `status` (`"resilient"` if `closed`, else `"protected"`).

## 4. Text Triage & Bundle Audit

- `triage_text_block(text)`: Splits non-empty stripped lines and passes them to `filter_dichotomy_of_control`.
- `audit_stoic_bundle(bundle)`: Runs both `filter_dichotomy_of_control` on `bundle["items"]` and `step_emotional_circuit_breaker` on `bundle["events"]`, returning `calm_and_focused: (agency_ratio >= 0.5 and final_state == "closed")`.

## 5. Dual-Backend Execution

- **Pure Safe Rust Worker (`stoic-worker`)**: Built from `rust/Cargo.toml` with `#![forbid(unsafe_code)]`. Invoked over line-delimited JSON stdio (`stoic-worker --worker`).
- **Pure-Python Fallback**: Exact algorithmic parity when `stoic-worker` is unavailable or `STOIC_DISABLE_RUST=1` is set.
- `backend` parameter accepts `"auto"` (default), `"rust"`, or `"python"`.

## 6. CLI & MCP Interfaces

- **CLI (`stoic-gate`)**: 9 subcommands: `filter`, `breaker`, `audit`, `next-actions`, `agency-score`, `triage-text`, `verify-license`, `benchmark`, `mcp`.
- **MCP Server (`stoic-gate-mcp`)**: Stdio JSON-RPC 2.0 (`protocolVersion: "2026-07-28"`) with 4 MiB line guard and 8 tools: `stoic_filter_dichotomy`, `stoic_step_breaker`, `stoic_audit_bundle`, `stoic_triage_text`, `stoic_next_actions`, `stoic_agency_score`, `stoic_verify_license`, `stoic_benchmark`.
