"""Command-line interface for stoic-gate (9 subcommands)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .engine import (
    audit_stoic_bundle,
    filter_dichotomy_of_control,
    step_emotional_circuit_breaker,
    triage_text_block,
    verify_license_token,
)
from .rust_core import benchmark_backends


def _read_json_input(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _emit(data: Any, *, as_json: bool = True) -> None:
    if as_json:
        print(json.dumps(data, indent=2))
    else:
        for k, v in data.items():
            print(f"{k}: {v}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="stoic-gate",
        description="Stoic dichotomy-of-control filter and Closed-Open-Half-Open emotional circuit breaker.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_flt = sub.add_parser("filter", help="Classify tasks/worries via dichotomy of control")
    p_flt.add_argument("input_json", type=Path)
    p_flt.add_argument("--json", action="store_true")

    p_brk = sub.add_parser("breaker", help="Run Closed->Open->Half-Open emotional circuit breaker")
    p_brk.add_argument("input_json", type=Path)
    p_brk.add_argument("--failure-threshold", type=int, default=3)
    p_brk.add_argument("--cooldown-steps", type=int, default=2)
    p_brk.add_argument("--recovery-probes", type=int, default=2)
    p_brk.add_argument("--json", action="store_true")

    p_aud = sub.add_parser("audit", help="Run full Stoic dichotomy + circuit-breaker bundle audit")
    p_aud.add_argument("input_json", type=Path)
    p_aud.add_argument("--json", action="store_true")

    p_next = sub.add_parser(
        "next-actions", help="Extract minimal controllable next actions from JSON"
    )
    p_next.add_argument("input_json", type=Path)
    p_next.add_argument("--json", action="store_true")

    p_ag = sub.add_parser("agency-score", help="Compute controllable agency ratio from JSON")
    p_ag.add_argument("input_json", type=Path)
    p_ag.add_argument("--json", action="store_true")

    p_tri = sub.add_parser("triage-text", help="Triage a multiline plain-text task/worry note")
    p_tri.add_argument("text", type=str)
    p_tri.add_argument("--json", action="store_true")

    p_lic = sub.add_parser("verify-license", help="Verify OSS MIT license status")
    p_lic.add_argument("--token", default=None)
    p_lic.add_argument("--json", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)
    p_bench.add_argument("--json", action="store_true")

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)
    if args.command == "filter":
        payload = _read_json_input(args.input_json)
        items = payload["items"] if isinstance(payload, dict) else payload
        _emit(filter_dichotomy_of_control(items), as_json=True)
        return 0
    if args.command == "breaker":
        payload = _read_json_input(args.input_json)
        events = payload["events"] if isinstance(payload, dict) else payload
        ft = (
            int(payload.get("failure_threshold", args.failure_threshold))
            if isinstance(payload, dict)
            else args.failure_threshold
        )
        cs = (
            int(payload.get("cooldown_steps", args.cooldown_steps))
            if isinstance(payload, dict)
            else args.cooldown_steps
        )
        rp = (
            int(payload.get("recovery_probes_required", args.recovery_probes))
            if isinstance(payload, dict)
            else args.recovery_probes
        )
        _emit(
            step_emotional_circuit_breaker(
                events,
                failure_threshold=ft,
                cooldown_steps=cs,
                recovery_probes_required=rp,
            ),
            as_json=True,
        )
        return 0
    if args.command == "audit":
        payload = _read_json_input(args.input_json)
        _emit(audit_stoic_bundle(payload), as_json=True)
        return 0
    if args.command == "next-actions":
        payload = _read_json_input(args.input_json)
        items = payload["items"] if isinstance(payload, dict) else payload
        res = filter_dichotomy_of_control(items)
        _emit(
            {"next_actions": res["next_actions"], "count": len(res["next_actions"])}, as_json=True
        )
        return 0
    if args.command == "agency-score":
        payload = _read_json_input(args.input_json)
        items = payload["items"] if isinstance(payload, dict) else payload
        res = filter_dichotomy_of_control(items)
        _emit({"agency_ratio": res["agency_ratio"], "status": res["status"]}, as_json=True)
        return 0
    if args.command == "triage-text":
        _emit(triage_text_block(args.text), as_json=True)
        return 0
    if args.command == "verify-license":
        _emit(verify_license_token(args.token), as_json=True)
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations), as_json=True)
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
