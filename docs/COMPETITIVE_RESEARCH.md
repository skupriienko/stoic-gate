# Competitive Research — `stoic-gate` (`v1.0.1`)

## Executive Summary

`stoic-gate` occupies a unique **deterministic operational-triage and circuit-breaker niche** for engineering teams and autonomous agents: separating controllable actions from external noise (*dichotomy of control*) and throttling reactive thrashing via a **`closed -> open -> half_open` FSM** with zero external runtime dependencies and a Pure Safe Rust (`#![forbid(unsafe_code)]`) worker. Adjacent open-source and managed ecosystems address different problems: **`Meta Llama Guard`**, **`OpenAI Moderation API`**, and **`Detoxify`** run ML-based text safety/toxicity classification; **`pybreaker`** implements Python circuit breakers strictly for unreliable network calls; and Google Jigsaw's **`Perspective API`** wound down at the end of 2026.

## Key Research Findings

1. **`OpenAI Moderation API` (`omni-moderation-latest`) Covers Multimodal Cloud Safety:** Free for OpenAI API customers (`https://platform.openai.com/docs/guides/moderation`), it returns multi-category confidence scores across text and images. It requires cloud data egress and offers no dichotomy-of-control triage or circuit-breaker FSM.
2. **`Meta Llama Guard` Leads Open-Source Custom Policy Classification:** Self-hosted LLM safety classifiers built on Llama (`https://github.com/meta-llama/PurpleLlama`) safeguard prompts and responses against jailbreaks and policy violations. They demand GPU infrastructure and do not compute `agency_ratio` or step emotional circuit breakers.
3. **`Perspective API` Sunset Creates Migration Pressure (End of 2026):** Google Jigsaw's cloud toxicity API wound down at the end of 2026, nudging lightweight toxicity scoring toward self-hosted open-source transformers like **`Detoxify`** (`https://github.com/unitaryai/detoxify`).
4. **`Detoxify` Provides Lightweight Self-Hosted Toxicity Scoring:** Built on BERT/RoBERTa, `Detoxify` outputs toxicity, insult, and identity-attack probabilities locally without requiring a generative LLM. It still requires PyTorch/Transformers and solves content moderation rather than agency triage.
5. **`pybreaker` Implements the Classic `Closed -> Open -> Half-Open` Pattern for I/O:** Python's `pybreaker` (`https://github.com/danielfm/pybreaker`) protects remote HTTP/DB calls from cascading failures using the same 3-state FSM topology that `stoic-gate` adapts for stressor streams and cooldown recovery probes.
6. **Cue-Based Determinism Beats ML Latency in Agent Pre-Flight Hooks:** For zero-dependency, millisecond-latency MCP tool calls (`stoic-gate-mcp`, `4 MiB` guard), deterministic Rust/Python cue matching guarantees repeatable outputs with zero API cost, zero GPU requirement, and zero prompt leakage.

## Competitor Profiles

### 1. `Meta Llama Guard` (`meta-llama/PurpleLlama`)
- **URL:** `https://github.com/meta-llama/PurpleLlama`
- **Strengths:** Open-source, customizable safety taxonomy, self-hosted data privacy, strong prompt/response policy classification.
- **Limitations vs `stoic-gate`:** Requires GPU hosting; solves content safety rather than dichotomy-of-control triage or `closed`/`open`/`half_open` stressor throttling.

### 2. `OpenAI Moderation API` (`omni-moderation-latest`)
- **URL:** `https://platform.openai.com/docs/guides/moderation`
- **Strengths:** Free for API users, handles text + images, high accuracy on hate/harassment/self-harm/violence categories.
- **Limitations vs `stoic-gate`:** Proprietary cloud API (third-party data egress, fixed taxonomy); no offline execution or circuit-breaker FSM.

### 3. `Detoxify` (`unitaryai/detoxify`)
- **URL:** `https://github.com/unitaryai/detoxify`
- **Strengths:** Fast self-hosted BERT/RoBERTa toxicity scoring without generative LLM overhead; customizable via fine-tuning.
- **Limitations vs `stoic-gate`:** Requires PyTorch/Transformers; scores profanity/toxicity rather than engineering agency vs. external noise.

### 4. `pybreaker` (`danielfm/pybreaker`)
- **URL:** `https://github.com/danielfm/pybreaker`
- **Strengths:** Lightweight Python implementation of the `closed -> open -> half_open` circuit-breaker pattern for flaky network dependencies.
- **Limitations vs `stoic-gate`:** Network-call decorator only; lacks dichotomy-of-control filtering, `agency_ratio`, Safe Rust worker, or MCP stdio server.

## Multi-Dimensional Comparison Matrix

| Dimension | `stoic-gate` | `Meta Llama Guard` | `OpenAI Moderation` | `Detoxify` | `pybreaker` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Zero External Runtime Deps** | Yes (`stdlib` + Rust) | No (GPU/LLM) | Cloud API | No (PyTorch) | Pure Python |
| **Dichotomy-of-Control Filter** | Yes (`engine.py`) | No | No | No | No |
| **`agency_ratio` & Next Actions** | Yes | No | No | No | No |
| **Circuit-Breaker FSM (`closed`/`open`/`half_open`)** | Yes (stressor stream) | No | No | No | Yes (I/O calls) |
| **Pure Safe Rust Worker (`0 unsafe`)** | Yes (`stoic-worker`) | No | No | No | No |
| **Built-In Stdio MCP Server** | Yes (8 tools) | No | No | No | No |
| **Multimodal Safety Classification** | No | Variant-dep | Yes (text+img) | No | No |
| **ML Toxicity / Jailbreak Detection** | No (cue-based) | Yes | Yes | Yes | No |
| **Offline / Zero-Egress Execution** | Yes | Yes (self-host) | No (cloud) | Yes | Yes |

## When Competitors Are Strictly Superior

- **Choose `Meta Llama Guard`** when you need self-hosted, customizable **LLM prompt/response safety classification** (prompt injections, jailbreaks, policy violations) with private VPC data control.
- **Choose `OpenAI Moderation API`** when you want a zero-cost, managed cloud API for **multimodal (text + image) content moderation**.
- **Choose `Detoxify`** when filtering **user-generated comment toxicity** (insults, profanity, identity attacks) self-hosted without running a full generative LLM.
- **Choose `pybreaker`** when wrapping Python **network/database client functions** with a standard I/O circuit breaker.

## Decision Summary

| Primary Need | Recommended Tool | Why |
| :--- | :--- | :--- |
| Deterministic agency triage + stressor circuit breaker via CLI/MCP | `stoic-gate` (`v1.0.1`) | Zero deps, Safe Rust worker, 8 MCP tools |
| Self-hosted LLM prompt/response safety guard | `Meta Llama Guard` | Customizable open-source classifier |
| Managed multimodal text+image moderation | `OpenAI Moderation API` | Free, zero-ops cloud endpoint |
| Lightweight self-hosted comment toxicity filter | `Detoxify` | BERT/RoBERTa without heavy LLM backbone |
| Python network-call circuit breaker | `pybreaker` | Minimal decorator for flaky I/O |

## Frequently Asked Questions

- **Is `stoic-gate` a medical or clinical mental-health tool?** No. It is a deterministic operational triage and circuit-breaker utility for engineering workflows and AI agents.
- **Can `stoic-gate` detect subtle sarcasm or semantic toxicity?** No. It is intentionally cue-based for zero-dependency predictability; pair with `Llama Guard` or `Detoxify` for ML NLP classification.
- **How do I force pure-Python execution?** Set `STOIC_DISABLE_RUST=1` in the environment to route through `src/stoic_gate/rust_core/fallback.py`.

## Primary Sources

- `meta-llama/PurpleLlama` (Llama Guard): https://github.com/meta-llama/PurpleLlama
- OpenAI Moderation API docs: https://platform.openai.com/docs/guides/moderation
- `unitaryai/detoxify`: https://github.com/unitaryai/detoxify
- `danielfm/pybreaker`: https://github.com/danielfm/pybreaker

## Research Methodology

- Moderation, safety-classifier, and circuit-breaker comparisons were verified via targeted web searches.
- All `stoic-gate` modules (`engine.py`, `rust_core/`, `rust/`, `cli.py`, `mcp_server.py`), symbols (`filter_dichotomy_of_control`, `step_emotional_circuit_breaker`, `triage_text_block`, `audit_stoic_bundle`, `verify_license_token`), and 8 MCP tools reflect the repository's `README.md`.
- Zero unverified benchmark figures or synthetic speedups are claimed in this document.

## Layer-by-Layer Positioning

| Layer | `stoic-gate` Role | Complementary Tool |
| :--- | :--- | :--- |
| Operational Agency Triage | Core strength (`filter_dichotomy_of_control`) | Host agent orchestrator |
| Stressor Cooldown FSM | Core strength (`step_emotional_circuit_breaker`) | `pybreaker` for network I/O |
| ML Toxicity / Policy Safety | Out of scope | `Meta Llama Guard`, `OpenAI Moderation`, `Detoxify` |

## Related Documentation

- [README](../README.md)
- [Architecture](ARCHITECTURE.md)
- [Specification](spec.md)
- [Quickstart Example](../examples/quickstart.py)
- [License](../LICENSE)

## Maintenance & Re-Audit Cadence

- Re-check `Meta Llama Guard`, `OpenAI Moderation API`, `Detoxify`, and `pybreaker` status annually.
- Confirm `stoic-worker` (`#![forbid(unsafe_code)]`) and `fallback.py` maintain exact 1:1 parity under `STOIC_DISABLE_RUST=1`.
- Verify `stoic-gate benchmark --iterations 200` and `examples/quickstart.py` before tagging any release.

## Glossary of Triage & Circuit-Breaker Terms

- **Dichotomy of Control:** Separating controllable actions (`agency`) from uncontrollable external events (`indifferents`).
- **`agency_ratio`:** Fraction of triaged items classified as actionable under direct operator control.
- **Circuit-Breaker FSM:** Three-state pattern (`closed -> open -> half_open -> closed`) preventing cascading reactive thrashing.
- **Cooldown Steps (`cooldown_steps`):** Minimum quiet period enforced in `open` state before permitting `half_open` recovery probes.
- **Recovery Probes (`recovery_probes_required`):** Consecutive non-stressor events (`False`) required to reset from `half_open` back to `closed`.
- **Cue-Based Classification:** Deterministic lexical matching avoiding ML inference latency, GPU cost, and non-determinism.

## Adoption Checklist

1. Run `stoic-gate triage-text` on sample operational backlog items to calibrate controllable vs. external cues.
2. Configure `failure_threshold`, `cooldown_steps`, and `recovery_probes_required` in `step_emotional_circuit_breaker()` to match team escalation cadence.
3. Pair with `Meta Llama Guard` or `Detoxify` whenever contextual toxicity or jailbreak detection is required.
4. Keep `stoic-gate-mcp` registered over stdio for low-latency deterministic pre-flight checks.

## Summary Comparison by Signal Type

| Signal Type | Recommended Tool | Rationale |
| :--- | :--- | :--- |
| Engineering agency vs. external noise | `stoic-gate` | Deterministic cue-based triage, zero deps |
| Consecutive stressor cooldown throttling | `stoic-gate` (`step_emotional_circuit_breaker`) | `closed -> open -> half_open` FSM |
| Network / DB call fault isolation | `pybreaker` | Dedicated I/O decorator |
| Semantic toxicity or jailbreak detection | `Meta Llama Guard` / `OpenAI Moderation` / `Detoxify` | ML classification |
