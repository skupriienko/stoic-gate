"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for stoic-gate."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .engine import (
    audit_stoic_bundle,
    filter_dichotomy_of_control,
    step_emotional_circuit_breaker,
    triage_text_block,
    verify_license_token,
)
from .rust_core import benchmark_backends

SERVER_NAME = "stoic-gate-mcp"
SERVER_VERSION = "1.0.2"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "stoic_filter_dichotomy",
        "description": "Separate controllable agency actions from external indifferents.",
        "inputSchema": {
            "type": "object",
            "required": ["items"],
            "properties": {"items": {"type": "array"}},
        },
    },
    {
        "name": "stoic_step_breaker",
        "description": "Run Closed -> Open -> Half-Open emotional circuit breaker.",
        "inputSchema": {
            "type": "object",
            "required": ["events"],
            "properties": {
                "events": {"type": "array"},
                "failure_threshold": {"type": "integer"},
                "cooldown_steps": {"type": "integer"},
                "recovery_probes_required": {"type": "integer"},
            },
        },
    },
    {
        "name": "stoic_audit_bundle",
        "description": "Run both dichotomy filter and emotional circuit breaker over a bundle.",
        "inputSchema": {
            "type": "object",
            "required": ["bundle"],
            "properties": {"bundle": {"type": "object"}},
        },
    },
    {
        "name": "stoic_triage_text",
        "description": "Triage multiline plain-text task/worry notes into controllable next actions.",
        "inputSchema": {
            "type": "object",
            "required": ["text"],
            "properties": {"text": {"type": "string"}},
        },
    },
    {
        "name": "stoic_next_actions",
        "description": "Extract minimal controllable next actions from an items list.",
        "inputSchema": {
            "type": "object",
            "required": ["items"],
            "properties": {"items": {"type": "array"}},
        },
    },
    {
        "name": "stoic_agency_score",
        "description": "Compute controllable agency ratio from an items list.",
        "inputSchema": {
            "type": "object",
            "required": ["items"],
            "properties": {"items": {"type": "array"}},
        },
    },
    {
        "name": "stoic_verify_license",
        "description": "Verify OSS MIT license status.",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}},
    },
    {
        "name": "stoic_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "stoic_filter_dichotomy":
        return filter_dichotomy_of_control(args["items"])
    if name == "stoic_step_breaker":
        return step_emotional_circuit_breaker(
            args["events"],
            failure_threshold=int(args.get("failure_threshold", 3)),
            cooldown_steps=int(args.get("cooldown_steps", 2)),
            recovery_probes_required=int(args.get("recovery_probes_required", 2)),
        )
    if name == "stoic_audit_bundle":
        return audit_stoic_bundle(args["bundle"])
    if name == "stoic_triage_text":
        return triage_text_block(str(args["text"]))
    if name == "stoic_next_actions":
        res = filter_dichotomy_of_control(args["items"])
        return {"next_actions": res["next_actions"], "count": len(res["next_actions"])}
    if name == "stoic_agency_score":
        res = filter_dichotomy_of_control(args["items"])
        return {"agency_ratio": res["agency_ratio"], "status": res["status"]}
    if name == "stoic_verify_license":
        return verify_license_token(args.get("token"))
    if name == "stoic_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
