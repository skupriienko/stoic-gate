# aurelius-stoic-gate

[![CI](https://github.com/skupriienko/aurelius-stoic-gate/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/aurelius-stoic-gate/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Zero-dependency Stoic dichotomy-of-control try/catch filter and Closed-Open-Half-Open emotional circuit breaker with Pure Safe Rust core.

## Why It Exists

Decision-making under operational stress degrades when controllable engineering actions are conflated with external noise, or when cascading stressors trigger reactive thrashing. `aurelius-stoic-gate` provides a deterministic dichotomy-of-control filter and a `Closed -> Open -> Half-Open` circuit breaker for triage and cooldown gating.

## First-Principles Architecture

- **`engine.py`**:
  - `filter_dichotomy_of_control` — Separates controllable agency actions from external indifferents and extracts minimal controllable next actions.
  - `step_emotional_circuit_breaker` — Deterministic `Closed -> Open -> Half-Open` state machine opening protective cooldowns when stressor density exceeds threshold and gating recovery probes.
  - `triage_text_block` & `audit_stoic_bundle` — Scores agency ratio and triages raw incident/journal text.
- **`rust_core/` & `rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust worker with pure-Python fallback parity.
- **`cli.py` & `mcp_server.py`**: 9 CLI subcommands (`filter`, `breaker`, `audit`, `next-actions`, `agency-score`, `triage-text`, `verify-license`, `benchmark`, `mcp`) and 8 MCP tools.

## Installation

```bash
pip install "git+https://github.com/skupriienko/aurelius-stoic-gate.git"

# Optional: build the Pure Safe Rust worker core
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

```bash
aurelius-stoic-gate triage-text --text "CI failed due to upstream outage; we can pin the lockfile."
aurelius-stoic-gate agency-score --text "Focus on deterministic tests and rollback readiness."
aurelius-stoic-gate benchmark --iterations 200
```

## Python API Quickstart

```python
from aurelius_stoic_gate import filter_dichotomy_of_control, step_emotional_circuit_breaker

filtered = filter_dichotomy_of_control(["Pin dependency lockfile", "Worry about market macro"])
breaker = step_emotional_circuit_breaker(state="closed", stressor_density=0.85, threshold=0.7)
```

## MCP Server Configuration

Add `aurelius-stoic-gate-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "aurelius-stoic-gate": {
      "command": "aurelius-stoic-gate-mcp",
      "args": []
    }
  }
}
```

## License

Released under the **MIT** License. See [`LICENSE`](LICENSE) for full terms.
