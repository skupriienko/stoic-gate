"""Integration tests for CLI (9 commands), MCP server (8 tools), and Rust worker."""
from __future__ import annotations

import json
from pathlib import Path

from aurelius_stoic_gate import cli, using_rust_backend
from aurelius_stoic_gate.mcp_server import PROTOCOL_VERSION, TOOLS, handle_rpc_request


def test_rust_worker_binary_is_available() -> None:
    assert using_rust_backend() is True


def test_cli_all_commands(tmp_path: Path) -> None:
    i_file = tmp_path / "items.json"
    i_file.write_text(json.dumps({"items": ["Write tests", "Fear market crash"]}), encoding="utf-8")
    assert cli.main(["filter", str(i_file), "--json"]) == 0
    assert cli.main(["next-actions", str(i_file), "--json"]) == 0
    assert cli.main(["agency-score", str(i_file), "--json"]) == 0

    e_file = tmp_path / "events.json"
    e_file.write_text(json.dumps({"events": [True, True, True, False, False]}), encoding="utf-8")
    assert cli.main(["breaker", str(e_file), "--json"]) == 0

    aud_file = tmp_path / "audit.json"
    aud_file.write_text(json.dumps({"items": ["Write docs"], "events": [False]}), encoding="utf-8")
    assert cli.main(["audit", str(aud_file), "--json"]) == 0
    assert cli.main(["triage-text", "Write docs\nWorry about market", "--json"]) == 0
    assert cli.main(["verify-license", "--json"]) == 0
    assert cli.main(["benchmark", "--iterations", "5", "--json"]) == 0


def test_mcp_initialize_and_eight_tools() -> None:
    init_resp = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init_resp is not None
    assert init_resp["result"]["protocolVersion"] == PROTOCOL_VERSION

    list_resp = handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert list_resp is not None
    assert len(list_resp["result"]["tools"]) == 8
    assert len(TOOLS) == 8

    calls = [
        ("aurelius_filter_dichotomy", {"items": ["Write tests"]}),
        ("aurelius_step_breaker", {"events": [False]}),
        ("aurelius_audit_bundle", {"bundle": {"items": [], "events": []}}),
        ("aurelius_triage_text", {"text": "Write tests"}),
        ("aurelius_next_actions", {"items": ["Write tests"]}),
        ("aurelius_agency_score", {"items": ["Write tests"]}),
        ("aurelius_verify_license", {}),
        ("aurelius_benchmark", {"iterations": 5}),
    ]
    for idx, (tool_name, args) in enumerate(calls, start=10):
        resp = handle_rpc_request(
            {
                "jsonrpc": "2.0",
                "id": idx,
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": args},
            }
        )
        assert resp is not None
        assert resp["result"]["isError"] is False
