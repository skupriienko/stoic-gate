"""Property-based tests (Hypothesis) for invariants and Rust/Python parity."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from stoic_gate import (
    filter_dichotomy_of_control,
    step_emotional_circuit_breaker,
    using_rust_backend,
)


@given(
    items=st.lists(
        st.text(
            alphabet=st.characters(min_codepoint=32, max_codepoint=126), min_size=0, max_size=60
        ),
        min_size=0,
        max_size=10,
    ),
)
@settings(max_examples=25)
def test_dichotomy_invariants_and_parity(items: list[str]) -> None:
    py_res = filter_dichotomy_of_control(items, backend="python")
    assert py_res["controllable_count"] + py_res["external_count"] + py_res["mixed_count"] == len(
        items
    )
    assert 0.0 <= py_res["agency_ratio"] <= 1.0
    if using_rust_backend():
        assert filter_dichotomy_of_control(items, backend="rust") == py_res


@given(
    events=st.lists(st.booleans(), min_size=0, max_size=15),
    thresh=st.integers(min_value=1, max_value=4),
)
@settings(max_examples=25)
def test_breaker_invariants_and_parity(events: list[bool], thresh: int) -> None:
    py_res = step_emotional_circuit_breaker(events, failure_threshold=thresh, backend="python")
    assert py_res["stressor_count"] + py_res["recovery_count"] == len(events)
    assert py_res["final_state"] in {"closed", "open", "half_open"}
    if using_rust_backend():
        assert (
            step_emotional_circuit_breaker(events, failure_threshold=thresh, backend="rust")
            == py_res
        )
