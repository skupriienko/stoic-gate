"""Mutation-killing boundary tests for aurelius-stoic-gate."""
from __future__ import annotations

from aurelius_stoic_gate import step_emotional_circuit_breaker


def test_breaker_re_trips_from_half_open_on_stressor() -> None:
    # 2 stressors trip -> 1 recovery -> half_open -> 1 stressor re-trips to open
    res = step_emotional_circuit_breaker(
        [True, True, False, True],
        failure_threshold=2,
        cooldown_steps=1,
        recovery_probes_required=2,
        backend="python",
    )
    assert res["trip_count"] == 2
    assert res["final_state"] == "open"
    assert res["history"] == ["closed", "open", "half_open", "open"]


def test_breaker_non_stressor_resets_closed_streak() -> None:
    res = step_emotional_circuit_breaker(
        [True, True, False, True, True],
        failure_threshold=3,
        backend="python",
    )
    assert res["trip_count"] == 0
    assert res["final_state"] == "closed"
