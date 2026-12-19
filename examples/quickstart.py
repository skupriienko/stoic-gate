"""Quickstart example for stoic-gate."""

from __future__ import annotations

import json

from stoic_gate import (
    audit_stoic_bundle,
    filter_dichotomy_of_control,
    step_emotional_circuit_breaker,
    triage_text_block,
    using_rust_backend,
)


def main() -> None:
    print(f"Rust worker active: {using_rust_backend()}")

    # 1. Dichotomy of control filter
    items = [
        "Write unit tests for the payment parser",
        "Fix retry backoff in webhook handler",
        "Worry about competitor market reaction",
        "Stress over macro stock price swings",
    ]
    filtered = filter_dichotomy_of_control(items)
    print("\n--- Dichotomy Filter ---")
    print(json.dumps(filtered, indent=2))
    assert filtered["controllable_count"] == 2
    assert filtered["external_count"] == 2
    assert filtered["agency_ratio"] == 0.5

    # 2. Emotional circuit breaker (Closed -> Open -> Half-Open -> Closed)
    events = [True, True, True, False, False, False, False]
    breaker = step_emotional_circuit_breaker(
        events,
        failure_threshold=3,
        cooldown_steps=2,
        recovery_probes_required=2,
    )
    print("\n--- Emotional Circuit Breaker ---")
    print(json.dumps(breaker, indent=2))
    assert breaker["trip_count"] == 1
    assert breaker["final_state"] == "closed"

    # 3. Multiline text triage
    note = (
        "Build deterministic regression suite\n"
        "Ruminate on past mistake that already happened\n"
        "Ship rollback runbook before deploy"
    )
    triaged = triage_text_block(note)
    print("\n--- Triage Text ---")
    print(f"agency_ratio={triaged['agency_ratio']}, status={triaged['status']}")
    assert triaged["controllable_count"] == 2
    assert triaged["external_count"] == 1

    # 4. Full bundle audit
    bundle_audit = audit_stoic_bundle(
        {
            "items": ["Write integration tests", "Measure latency p99"],
            "events": [False, False],
        }
    )
    print("\n--- Bundle Audit ---")
    print(f"calm_and_focused={bundle_audit['calm_and_focused']}")
    assert bundle_audit["calm_and_focused"] is True


if __name__ == "__main__":
    main()
