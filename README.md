# aurelius-stoic-gate

Zero-dependency Stoic dichotomy-of-control `try/catch` filter and `Closed -> Open -> Half-Open` emotional circuit breaker with a Pure Safe Rust core (`#![forbid(unsafe_code)]`), Python fallback parity, 9-command CLI, and stdio MCP server (`protocolVersion: 2026-07-28`).

## Core Capabilities

1. **Dichotomy of Control Filter (`filter_dichotomy_of_control`)**: Separates controllable agency actions from external indifferents and extracts minimal controllable next actions.
2. **Emotional Circuit Breaker (`step_emotional_circuit_breaker`)**: Deterministic `Closed -> Open -> Half-Open` state machine opening protective cooldowns when stressor density exceeds threshold and gating gradual recovery probes.

## Architecture

- **Pure Safe Rust Worker (`rust/`)**: `aurelius-stoic-worker` with `#![forbid(unsafe_code)]` and zero external crates.
- **Python Package (`src/aurelius_stoic_gate/`)**: Exact fallback parity (`AURELIUS_DISABLE_RUST=1` forces pure Python), 9-command CLI (`cli.py`), and 8-tool stdio JSON-RPC 2.0 MCP server (`mcp_server.py`, 4 MiB line guard).
- **5-Tier Tests (`tests/`)**: `unit`, `property`, `mutation`, `fuzz`, and `integration`.

## License

MIT. See [LICENSE](LICENSE).
