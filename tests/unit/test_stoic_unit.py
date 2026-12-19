"""Unit tests for stoic-gate."""

from __future__ import annotations

from stoic_gate import (
    audit_stoic_bundle,
    filter_dichotomy_of_control,
    step_emotional_circuit_breaker,
    triage_text_block,
    verify_license_token,
)


def test_filter_dichotomy_of_control_separates_external() -> None:
    items = [
        {"item_id": "t1", "text": "Write unit tests for the parser"},
        {"item_id": "t2", "text": "Worry about competitor market reaction"},
    ]
    res = filter_dichotomy_of_control(items, backend="python")
    assert res["controllable_count"] == 1
    assert res["external_count"] == 1
    assert res["agency_ratio"] == 0.5
    assert res["status"] == "filtered"


def test_step_emotional_circuit_breaker_full_cycle() -> None:
    events = [True, True, True, False, False, False, False]
    res = step_emotional_circuit_breaker(
        events,
        failure_threshold=3,
        cooldown_steps=2,
        recovery_probes_required=2,
        backend="python",
    )
    assert res["trip_count"] == 1
    assert res["final_state"] == "closed"
    assert res["history"] == [
        "closed",
        "closed",
        "open",
        "open",
        "half_open",
        "half_open",
        "closed",
    ]


def test_triage_audit_and_license() -> None:
    tri = triage_text_block("Write integration tests\nFear macro market crash", backend="python")
    assert tri["controllable_count"] == 1
    assert tri["external_count"] == 1

    aud = audit_stoic_bundle(
        {"items": ["Write docs"], "events": [False, False]},
        backend="python",
    )
    assert aud["calm_and_focused"] is True

    lic = verify_license_token()
    assert lic["valid"] is True
    assert lic["license"] == "MIT"
