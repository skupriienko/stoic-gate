"""Pure-Python fallback algorithms with exact parity to aurelius-stoic-worker."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

_CONTROLLABLE_CUES: tuple[str, ...] = (
    "my ",
    "i can",
    "i will",
    "write ",
    "test ",
    "refactor ",
    "ship ",
    "schedule ",
    "prepare ",
    "decide ",
    "review ",
    "build ",
    "fix ",
    "deploy ",
    "measure ",
    "ask ",
    "document ",
)

_EXTERNAL_CUES: tuple[str, ...] = (
    "market",
    "competitor",
    "weather",
    "they think",
    "their reaction",
    "stock price",
    "macro",
    "past mistake",
    "already happened",
    "cannot control",
    "out of my hands",
    "other team",
    "rumor",
    "algorithm change",
)


def _round4(v: float) -> float:
    return round(v, 4)


def ping() -> dict[str, Any]:
    return {"worker": "python-fallback", "version": "1.0.0", "forbid_unsafe": True}


def filter_dichotomy_of_control(items: Sequence[Any]) -> dict[str, Any]:
    controllable_count = 0
    external_count = 0
    mixed_count = 0
    next_actions: list[str] = []
    classified: list[dict[str, Any]] = []

    for idx, raw in enumerate(items):
        if isinstance(raw, Mapping):
            iid = str(raw.get("item_id", "")).strip() or f"item-{idx}"
            text = str(raw.get("text", "")).strip()
        elif isinstance(raw, str):
            iid = f"item-{idx}"
            text = raw.strip()
        else:
            raise TypeError(f"Item at index {idx} must be string or mapping")

        lower = text.lower()
        c_hits = sum(1 for c in _CONTROLLABLE_CUES if c in lower)
        e_hits = sum(1 for e in _EXTERNAL_CUES if e in lower)
        snippet = text[:80]

        if e_hits > c_hits:
            external_count += 1
            category = "external_indifferent"
            actionable = False
            next_action = "Release attachment and redirect effort to controllable preparation."
        elif c_hits > 0:
            controllable_count += 1
            category = "controllable_agency"
            actionable = True
            next_action = f"Execute minimal controllable step: {snippet}"
            next_actions.append(next_action)
        else:
            mixed_count += 1
            category = "mixed_reframe"
            actionable = True
            next_action = f"Isolate controllable response within: {snippet}"
            next_actions.append(next_action)

        classified.append(
            {
                "item_id": iid,
                "category": category,
                "actionable": actionable,
                "next_action": next_action,
            }
        )

    total = len(items)
    agency_ratio = _round4((controllable_count + mixed_count) / total) if total > 0 else 1.0
    status = "focused" if external_count == 0 else "filtered"

    return {
        "total_items": total,
        "controllable_count": controllable_count,
        "external_count": external_count,
        "mixed_count": mixed_count,
        "agency_ratio": agency_ratio,
        "next_actions": next_actions,
        "classified": classified,
        "status": status,
    }


def step_emotional_circuit_breaker(
    events: Sequence[Any],
    *,
    failure_threshold: int = 3,
    cooldown_steps: int = 2,
    recovery_probes_required: int = 2,
) -> dict[str, Any]:
    f_thresh = max(1, int(failure_threshold))
    c_steps = max(1, int(cooldown_steps))
    r_req = max(1, int(recovery_probes_required))

    state = "closed"
    stressor_streak = 0
    cooldown_remaining = 0
    recovery_streak = 0
    trip_count = 0
    stressor_count = 0
    recovery_count = 0
    history: list[str] = []

    for idx, raw in enumerate(events):
        if isinstance(raw, Mapping):
            if "stressor" in raw and isinstance(raw["stressor"], bool):
                is_stressor = raw["stressor"]
            else:
                is_stressor = str(raw.get("kind", "")).strip().lower() == "stressor"
        elif isinstance(raw, bool):
            is_stressor = raw
        else:
            raise TypeError(f"Event at index {idx} must be bool or mapping")

        if is_stressor:
            stressor_count += 1
        else:
            recovery_count += 1

        if state == "closed":
            if is_stressor:
                stressor_streak += 1
                if stressor_streak >= f_thresh:
                    state = "open"
                    cooldown_remaining = c_steps
                    trip_count += 1
            else:
                stressor_streak = 0
        elif state == "open":
            if is_stressor:
                cooldown_remaining = c_steps
            else:
                cooldown_remaining = max(0, cooldown_remaining - 1)
                if cooldown_remaining == 0:
                    state = "half_open"
                    recovery_streak = 0
        elif state == "half_open":
            if is_stressor:
                state = "open"
                cooldown_remaining = c_steps
                recovery_streak = 0
                trip_count += 1
            else:
                recovery_streak += 1
                if recovery_streak >= r_req:
                    state = "closed"
                    stressor_streak = 0
                    recovery_streak = 0

        history.append(state)

    status = "resilient" if state == "closed" else "protected"
    return {
        "event_count": len(events),
        "final_state": state,
        "trip_count": trip_count,
        "stressor_count": stressor_count,
        "recovery_count": recovery_count,
        "cooldown_remaining": cooldown_remaining,
        "history": history,
        "status": status,
    }
