# stoic-gate

[![CI](https://github.com/skupriienko/stoic-gate/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/stoic-gate/actions/workflows/ci.yml)
![Version](https://img.shields.io/badge/version-1.0.1-blue.svg)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Stop reactive thrashing and wasted effort on uncontrollable external noise—deterministic dichotomy-of-control triage and `Closed -> Open -> Half-Open` emotional circuit breaking with a Pure Safe Rust core.

## The Problem
Operational stress degrades engineering judgment in two predictable ways: teams burn cycles on external events they cannot control (market swings, upstream outages, rumors), and cascading stressors trigger reactive thrashing instead of a structured cooldown.

`stoic-gate` gives humans and autonomous agents two deterministic guardrails:
1. **Dichotomy of Control Filter** — Separates controllable agency actions from external indifferents, computes an `agency_ratio`, and extracts minimal actionable next steps.
2. **Emotional Circuit Breaker** — Trips from `closed` to `open` when consecutive stressors hit `failure_threshold`, enforces a `cooldown_steps` recovery window, and gates return to `closed` through `half_open` recovery probes.

```
Stressors / Items -> [Dichotomy Filter] -> [Closed -> Open -> Half-Open Breaker] -> Actionable Next Steps
```

## Installation

```bash
pip install "git+https://github.com/skupriienko/stoic-gate.git"

# Optional: build the Pure Safe Rust worker core
cargo build --release --manifest-path rust/Cargo.toml
```

## Quickstart

### CLI Quickstart

```bash
stoic-gate triage-text $'Write unit tests for parser\nWorry about market crash'
stoic-gate verify-license
stoic-gate benchmark --iterations 200
```

## Python API Quickstart

```python
from stoic_gate import (
    audit_stoic_bundle,
    filter_dichotomy_of_control,
    step_emotional_circuit_breaker,
)

filtered = filter_dichotomy_of_control(
    [
        "Write unit tests for the payment parser",
        "Worry about competitor market reaction",
    ]
)

breaker = step_emotional_circuit_breaker(
    [True, True, True, False, False, False, False],
    failure_threshold=3,
    cooldown_steps=2,
    recovery_probes_required=2,
)

audit = audit_stoic_bundle(
    {
        "items": ["Write integration tests", "Measure latency p99"],
        "events": [False, False],
    }
)
```

See [`examples/quickstart.py`](examples/quickstart.py) for a runnable end-to-end script.

## MCP Server Configuration

Add `stoic-gate-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "stoic-gate": {
      "command": "stoic-gate-mcp",
      "args": []
    }
  }
}
```

Available MCP tools: `stoic_filter_dichotomy`, `stoic_step_breaker`, `stoic_audit_bundle`, `stoic_triage_text`, `stoic_next_actions`, `stoic_agency_score`, `stoic_verify_license`, `stoic_benchmark`.

## Technical Architecture & Specialist Reference

- **`src/stoic_gate/engine.py`**: High-level API (`filter_dichotomy_of_control`, `step_emotional_circuit_breaker`, `triage_text_block`, `audit_stoic_bundle`, `verify_license_token`).
- **`src/stoic_gate/rust_core/` & `rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust worker (`stoic-worker --worker`) communicating over line-delimited JSON stdio, with exact algorithmic parity in `fallback.py` (`STOIC_DISABLE_RUST=1` forces pure Python).
- **`src/stoic_gate/cli.py`**: 9 subcommands (`filter`, `breaker`, `audit`, `next-actions`, `agency-score`, `triage-text`, `verify-license`, `benchmark`, `mcp`).
- **`src/stoic_gate/mcp_server.py`**: Zero-dependency stdio JSON-RPC 2.0 MCP server with a 4 MiB line guard.
- **Full Specification**: See [`docs/spec.md`](docs/spec.md).

## Competitive Comparison Matrix

| Capability | `stoic-gate` | `Meta Llama Guard` | `OpenAI Moderation` | `Detoxify` | `pybreaker` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Dichotomy-of-control filter | Deterministic | No | No | No | No |
| Emotional circuit-breaker FSM | `closed`/`open`/`half_open` | No | No | No | Network only |
| Zero runtime dependencies | Yes (`stdlib` + Rust) | GPU / LLM | Cloud API | PyTorch | Pure Python |
| Pure Safe Rust + MCP stdio | Yes (`#![forbid(unsafe_code)]`) | No | No | No | No |
| ML toxicity / policy classification | No (cue-based) | Yes | Yes | Yes | No |

See [`docs/COMPETITIVE_RESEARCH.md`](docs/COMPETITIVE_RESEARCH.md) and [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for details.

## When NOT to Use

- **Clinical or medical mental-health care**: `stoic-gate` is an operational triage and circuit-breaker utility for engineering workflows, not a medical or psychological diagnostic tool.
- **ML-based semantic sentiment analysis**: Classification is intentionally deterministic and cue-based for zero-dependency predictability; if you need contextual NLP across arbitrary prose, pair it with an LLM or classifier.

## Maintainer

Serhii Kupriienko (@skupriienko) — [https://github.com/skupriienko](https://github.com/skupriienko) · [https://skupriienko.github.io/](https://skupriienko.github.io/)

## License

Released under the **MIT** License. See [`LICENSE`](LICENSE) for full terms.
