"""Core aurelius-stoic-gate engine."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from .rust_core import (
    filter_dichotomy_of_control_raw,
    step_emotional_circuit_breaker_raw,
)


def filter_dichotomy_of_control(
    items: Sequence[Any],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Separate controllable agency actions from external indifferents."""
    return filter_dichotomy_of_control_raw(items, backend=backend)


def step_emotional_circuit_breaker(
    events: Sequence[Any],
    *,
    failure_threshold: int = 3,
    cooldown_steps: int = 2,
    recovery_probes_required: int = 2,
    backend: str = "auto",
) -> dict[str, Any]:
    """Run Closed -> Open -> Half-Open emotional circuit breaker state machine."""
    return step_emotional_circuit_breaker_raw(
        events,
        failure_threshold=failure_threshold,
        cooldown_steps=cooldown_steps,
        recovery_probes_required=recovery_probes_required,
        backend=backend,
    )


def triage_text_block(text: str, *, backend: str = "auto") -> dict[str, Any]:
    """Split a multiline worry/task dump into lines and run dichotomy filter."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return filter_dichotomy_of_control(lines, backend=backend)


def audit_stoic_bundle(bundle: Mapping[str, Any], *, backend: str = "auto") -> dict[str, Any]:
    """Run both dichotomy-of-control filter and emotional circuit breaker over a bundle."""
    dichotomy = filter_dichotomy_of_control(bundle.get("items", []), backend=backend)
    breaker = step_emotional_circuit_breaker(
        bundle.get("events", []),
        failure_threshold=int(bundle.get("failure_threshold", 3)),
        cooldown_steps=int(bundle.get("cooldown_steps", 2)),
        recovery_probes_required=int(bundle.get("recovery_probes_required", 2)),
        backend=backend,
    )
    calm_and_focused = (
        dichotomy["agency_ratio"] >= 0.5 and breaker["final_state"] == "closed"
    )
    return {
        "calm_and_focused": calm_and_focused,
        "dichotomy": dichotomy,
        "breaker": breaker,
    }


def verify_license_token(token: str | None = None) -> dict[str, Any]:
    """Verify OSS MIT distribution metadata."""
    return {
        "valid": True,
        "tier": "oss",
        "license": "MIT",
        "token_supplied": bool(token),
    }
