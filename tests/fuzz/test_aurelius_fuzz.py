"""Fuzz and adversarial input resilience tests."""
from __future__ import annotations

import io
import json

from aurelius_stoic_gate.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server
from aurelius_stoic_gate.rust_core.fallback import (
    filter_dichotomy_of_control,
    step_emotional_circuit_breaker,
)


def test_fuzz_empty_inputs() -> None:
    assert filter_dichotomy_of_control([])["status"] == "focused"
    assert step_emotional_circuit_breaker([])["final_state"] == "closed"


def test_mcp_4mib_guard_and_malformed_json() -> None:
    oversized = "x" * (MAX_STDIN_LINE_BYTES + 16) + "\n"
    bad_json = "{not-valid-json\n"
    stdin = io.StringIO(oversized + bad_json)
    stdout = io.StringIO()
    run_stdio_server(stdin=stdin, stdout=stdout)
    lines = [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]
    assert len(lines) == 2
    assert lines[0]["error"]["code"] == -32600
    assert lines[1]["error"]["code"] == -32700
