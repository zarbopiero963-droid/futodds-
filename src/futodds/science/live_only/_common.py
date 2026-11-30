"""Shared helpers for the LIVE_ONLY package (in-play time in minutes, rates per 90')."""

from __future__ import annotations

import math

from futodds.science.b3_common import ScienceBatch3Error, require_positive

MATCH_MINUTES = 90.0


def check_minute(minute: float, name: str = "minute") -> float:
    m = float(minute)
    if not math.isfinite(m) or m < 0 or m > MATCH_MINUTES:
        raise ScienceBatch3Error(f"{name} must lie in [0, 90]")
    return m


def check_kappa(kappa: float) -> float:
    k = float(kappa)
    if not math.isfinite(k) or abs(k) >= 1:
        raise ScienceBatch3Error("kappa must lie in (-1, 1) so the intensity stays positive")
    return k


def cum_intensity(lam_per90: float, a: float, b: float, kappa: float = 0.0) -> float:
    """∫_a^b r(t) dt with r(t) = (λ/90)(1 + κ(t − 45)/45): a linear in-match profile
    whose 0–90 average equals λ/90 (Dixon & Robinson 1998 report rising intensity)."""
    lam = require_positive("lambda", lam_per90, strict=False)
    k = check_kappa(kappa)
    a, b = check_minute(a, "start"), check_minute(b, "end")
    if b < a:
        raise ScienceBatch3Error("end must be >= start")
    return lam / MATCH_MINUTES * ((b - a) + k * ((b - 45.0) ** 2 - (a - 45.0) ** 2) / 90.0)
