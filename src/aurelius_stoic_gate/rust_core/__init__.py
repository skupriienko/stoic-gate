"""Rust-first dispatch layer with exact pure-Python fallback parity."""
from __future__ import annotations

import time
from collections.abc import Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'aurelius-stoic-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}; expected 'auto', 'rust', or 'python'.")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def filter_dichotomy_of_control_raw(
    items: Sequence[Any],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(i) if hasattr(i, "items") else i for i in items]
    res = _dispatch("filter_dichotomy_of_control", {"items": norm}, backend)
    return res if res is not None else fallback.filter_dichotomy_of_control(norm)


def step_emotional_circuit_breaker_raw(
    events: Sequence[Any],
    *,
    failure_threshold: int = 3,
    cooldown_steps: int = 2,
    recovery_probes_required: int = 2,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(e) if hasattr(e, "items") else e for e in events]
    payload: dict[str, Any] = {
        "events": norm,
        "failure_threshold": int(failure_threshold),
        "cooldown_steps": int(cooldown_steps),
        "recovery_probes_required": int(recovery_probes_required),
    }
    res = _dispatch("step_emotional_circuit_breaker", payload, backend)
    return (
        res
        if res is not None
        else fallback.step_emotional_circuit_breaker(
            norm,
            failure_threshold=failure_threshold,
            cooldown_steps=cooldown_steps,
            recovery_probes_required=recovery_probes_required,
        )
    )


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    items = ["Write unit tests for parser", "Worry about competitor market reaction"]
    events = [True, True, True, False, False, False, False]

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.filter_dichotomy_of_control(items)
        fallback.step_emotional_circuit_breaker(events)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            filter_dichotomy_of_control_raw(items, backend="rust")
            step_emotional_circuit_breaker_raw(events, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    return {
        "iterations": iters,
        "rust_available": rust_avail,
        "python_us_per_iter": round(py_us, 2),
        "rust_us_per_iter": round(rust_us, 2) if rust_us is not None else None,
        "backend_active": "rust" if rust_avail else "python",
    }
