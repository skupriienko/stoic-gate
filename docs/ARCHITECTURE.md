# Architecture — `stoic-gate` (`v1.0.1`)

`stoic-gate` provides deterministic **dichotomy-of-control triage** and a **`closed -> open -> half_open` emotional circuit breaker** for human and autonomous-agent engineering workflows. It ships with **zero external Python runtime dependencies**, a **Pure Safe Rust (`#![forbid(unsafe_code)]`)** stdio worker (`stoic-worker --worker`), exact Python fallback parity (`STOIC_DISABLE_RUST=1`), a 9-subcommand CLI (`stoic-gate`), and an 8-tool stdio JSON-RPC 2.0 MCP `2026-07-28` server (`stoic-gate-mcp`) with a `4 MiB` line guard.

## Dual-Plane Triage & Circuit-Breaker Pipeline

```text
  Items / Text Block / Stressor Event Stream [bool, ...]
                             |
                             v
  +-------------------------------------------------------------------+
  |  src/stoic_gate/engine.py (Python 3.10+ Stdlib Facade)            |
  |  1. filter_dichotomy_of_control()  -> controllable vs external    |
  |  2. step_emotional_circuit_breaker() -> closed/open/half_open FSM |
  |  3. triage_text_block() / audit_stoic_bundle()                    |
  +---------------------------------+---------------------------------+
                                    |
                  +-----------------+-----------------+
                  |                                   |
                  v                                   v
  +-------------------------------+  +--------------------------------+
  |  rust/ (stoic-worker --worker)|  |  rust_core/fallback.py         |
  |  Pure Safe Rust               |  |  1:1 exact parity              |
  |  #![forbid(unsafe_code)]      |  |  (STOIC_DISABLE_RUST=1)        |
  +-------------------------------+  +--------------------------------+
                                    |
                                    v
  +-------------------------------------------------------------------+
  |  cli.py (9 subcommands) | mcp_server.py (8 tools, 4 MiB guard)    |
  +-------------------------------------------------------------------+
```

## Module Breakdown (`src/stoic_gate/` & `rust/`)

| Component | Path | Responsibility |
| :--- | :--- | :--- |
| High-Level Engine | `src/stoic_gate/engine.py` | `filter_dichotomy_of_control`, `step_emotional_circuit_breaker`, `triage_text_block`, `audit_stoic_bundle`, `verify_license_token` |
| Rust Bridge & Fallback | `src/stoic_gate/rust_core/`, `rust/` | `#![forbid(unsafe_code)]` Pure Safe Rust worker (`stoic-worker --worker`) over line-delimited JSON stdio; exact parity in `fallback.py` |
| CLI | `src/stoic_gate/cli.py` | 9 subcommands: `filter`, `breaker`, `audit`, `next-actions`, `agency-score`, `triage-text`, `verify-license`, `benchmark`, `mcp` |
| MCP Server | `src/stoic_gate/mcp_server.py` | 8 stdio JSON-RPC 2.0 MCP tools (`protocolVersion: 2026-07-28`, `4 MiB` line guard) |

## Exposed MCP Tools (`stoic-gate-mcp`)

1. `stoic_filter_dichotomy` — Separates controllable actions from external indifferents.
2. `stoic_step_breaker` — Steps the `closed -> open -> half_open -> closed` circuit-breaker FSM.
3. `stoic_audit_bundle` — Runs combined dichotomy triage and breaker evaluation.
4. `stoic_triage_text` — Parses multi-line text blocks into agency vs. noise.
5. `stoic_next_actions` — Extracts minimal actionable next steps.
6. `stoic_agency_score` — Computes `agency_ratio`.
7. `stoic_verify_license` — Offline license verification.
8. `stoic_benchmark` — Compares Rust worker vs. pure-Python fallback throughput.

## Circuit-Breaker State Machine

- **`closed`:** Normal operation; consecutive stressor events (`True`) increment the failure counter.
- **`open`:** Triggered when consecutive stressors reach `failure_threshold`; enforces a `cooldown_steps` recovery window to stop reactive thrashing.
- **`half_open`:** After cooldown elapses, requires `recovery_probes_required` consecutive non-stressor events (`False`) before returning to `closed`. Any stressor during `half_open` re-trips to `open`.

## Failure Modes & Effects Analysis (AIAG-VDA FMEA)

| ID | Failure Mode | Effect | S | O | D | AP | Mitigation |
| :--- | :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| SG-01 | Used as clinical mental-health tool | Unsafe reliance on heuristic | 9 | 2 | 2 | High | Explicit non-goal in README & ARCHITECTURE |
| SG-02 | Expected ML sentiment/toxicity detection | Nuanced sarcasm/context missed | 6 | 4 | 2 | Low | Document cue-based design; pair with `Llama Guard` / `Detoxify` |
| SG-03 | Rust worker binary absent at runtime | Native path unavailable | 5 | 4 | 2 | Low | Transparent 1:1 fallback via `fallback.py` |
| SG-04 | Oversized MCP stdio line (`> 4 MiB`) | Host agent memory spike | 7 | 3 | 2 | Med | Hard `4 MiB` line guard in `mcp_server.py` |
| SG-05 | Zero `failure_threshold` or negative cooldown | Invalid FSM transitions | 7 | 3 | 2 | Med | Parameter validation inside `step_emotional_circuit_breaker` |
| SG-06 | Parity drift between Rust and Python | Divergent JSON verdicts | 8 | 2 | 2 | Med | Parity check with `STOIC_DISABLE_RUST=1` |

## Operational Runbook

```bash
# Install and optionally build Pure Safe Rust worker
pip install "git+https://github.com/skupriienko/stoic-gate.git"
cargo build --release --manifest-path rust/Cargo.toml

# Triage multi-line operational text
stoic-gate triage-text $'Write unit tests for parser\nWorry about market crash'

# Verify license and run local benchmark
stoic-gate verify-license
stoic-gate benchmark --iterations 200
```

## Explicit Architectural Non-Goals

- **Not Clinical or Medical Mental-Health Care:** Operational triage utility for engineering workflows, not psychological diagnosis.
- **Not ML Semantic Sentiment / Toxicity Classification:** Intentionally deterministic and cue-based; pair with **`Llama Guard`**, **`OpenAI Moderation`**, or **`Detoxify`** for contextual NLP classification.

## Packaging & Security Posture

- Python `3.10+`, **zero external runtime dependencies**, MIT licensed (`LICENSE`).
- Pure Safe Rust worker (`#![forbid(unsafe_code)]`) over line-delimited JSON stdio.
- Zero outbound network calls.

## Related Documentation

- [README](../README.md)
- [Specification](spec.md)
- [Competitive Research](COMPETITIVE_RESEARCH.md)
- [Quickstart Example](../examples/quickstart.py)
- [License](../LICENSE)

## Compatibility Notes

- Toggle pure-Python execution explicitly via `STOIC_DISABLE_RUST=1`.
- Works identically on Linux and macOS inside CI pipelines and stdio MCP hosts.
- Exposes 9 CLI subcommands and 8 MCP tools (`protocolVersion: 2026-07-28`).
- `stoic-worker --worker` compiles with `#![forbid(unsafe_code)]` and zero external crates.
- All outputs are deterministic JSON suitable for scripted pre-flight gating.
