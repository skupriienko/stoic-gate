# Changelog

All notable changes to `stoic-gate` are documented in this file.

## [1.0.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.0.1] - 2026-12-08

### Changed
- Renamed repository, distribution, Python package, CLI (`stoic-gate`), MCP server (`stoic-gate-mcp` / `stoic_*` tools), and Rust crate/worker (`stoic_core` / `stoic-worker`) from `aurelius-stoic-gate` to `stoic-gate`.
- Updated `pyproject.toml` description and `README.md` with pain-first framing, verified CLI/Python examples, technical architecture reference, `When NOT to Use`, and maintainer metadata.

### Added
- Added runnable end-to-end `examples/quickstart.py` and `docs/spec.md` specification.

## [1.0.0] - 2026-12-07

### Added
- Initial release with dichotomy-of-control filter, `Closed -> Open -> Half-Open` emotional circuit breaker, Pure Safe Rust (`#![forbid(unsafe_code)]`) worker with Python fallback parity, 9 CLI subcommands, and stdio JSON-RPC 2.0 MCP server.
