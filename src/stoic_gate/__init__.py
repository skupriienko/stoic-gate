"""Zero-dependency Stoic dichotomy filter and emotional circuit breaker with Pure Safe Rust core."""

from __future__ import annotations

from .engine import (
    audit_stoic_bundle,
    filter_dichotomy_of_control,
    step_emotional_circuit_breaker,
    triage_text_block,
    verify_license_token,
)
from .rust_core import benchmark_backends, using_rust_backend

__version__ = "1.0.2"

__all__ = [
    "__version__",
    "audit_stoic_bundle",
    "benchmark_backends",
    "filter_dichotomy_of_control",
    "step_emotional_circuit_breaker",
    "triage_text_block",
    "using_rust_backend",
    "verify_license_token",
]
