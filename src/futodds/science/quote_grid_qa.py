"""E07 #242/#243: theoretical quote-grid diagnostics, no execution or sizing."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction
import re
from typing import Iterable

_DECIMAL = re.compile(r"[0-9]{1,9}(?:\.[0-9]{1,12})?")


@dataclass(frozen=True)
class QuoteScope:
    fixture: str
    market: str
    period: str
    settlement_rule: str
    snapshot_utc: datetime


@dataclass(frozen=True)
class BackQuote:
    scope: QuoteScope
    outcome: str
    source: str
    decimal_odds: str


@dataclass(frozen=True)
class QuoteGridDiagnostic:
    implied_sum: Fraction
    classification: str


def _scan(scope: QuoteScope, outcomes: tuple[str, ...], quotes: Iterable[BackQuote],
          size: int) -> QuoteGridDiagnostic:
    if (not isinstance(scope, QuoteScope)
            or any(not isinstance(x, str) or not x.strip()
                   for x in (scope.fixture, scope.market, scope.period, scope.settlement_rule))
            or not isinstance(scope.snapshot_utc, datetime)
            or scope.snapshot_utc.utcoffset() is None
            or scope.snapshot_utc.utcoffset().total_seconds() != 0):
        raise ValueError("A qualified market scope and common UTC snapshot are required.")
    if (not isinstance(outcomes, tuple) or len(outcomes) != size
            or any(not isinstance(x, str) or not x.strip() for x in outcomes)
            or len(set(outcomes)) != size):
        raise ValueError("A complete, distinct outcome partition is required.")

    allowed = frozenset(outcomes)
    best: dict[str, Fraction] = {}
    seen: set[tuple[str, str]] = set()
    for quote in quotes:
        if (not isinstance(quote, BackQuote) or quote.scope != scope
                or quote.outcome not in allowed or not isinstance(quote.source, str)
                or not quote.source.strip()):
            raise ValueError("Mixed scope or unqualified offer.")
        key = (quote.outcome, quote.source)
        if key in seen:
            raise ValueError("Duplicate offer in the same quote grid.")
        seen.add(key)
        odds = quote.decimal_odds
        if not isinstance(odds, str) or not _DECIMAL.fullmatch(odds):
            raise ValueError("Odds must be a bounded decimal string.")
        price = Fraction(odds)
        if price <= 1:
            raise ValueError("Decimal odds must be greater than one.")
        best[quote.outcome] = max(best.get(quote.outcome, price), price)

    if best.keys() != allowed:
        raise ValueError("Missing quote for part of the outcome partition.")
    total = sum((1 / price for price in best.values()), Fraction())
    classification = (
        "THEORETICAL_UNDERROUND" if total < 1 else "FAIR_THRESHOLD" if total == 1 else "OVERROUND"
    )
    return QuoteGridDiagnostic(total, classification)


def scan_two_way(scope: QuoteScope, outcomes: tuple[str, ...],
                 quotes: Iterable[BackQuote]) -> QuoteGridDiagnostic:
    """Compare a caller-qualified exhaustive two-way partition. No liquidity claim."""
    return _scan(scope, outcomes, quotes, 2)


def scan_three_way(scope: QuoteScope, outcomes: tuple[str, ...],
                   quotes: Iterable[BackQuote]) -> QuoteGridDiagnostic:
    """Compare a caller-qualified exhaustive three-way partition. No liquidity claim."""
    return _scan(scope, outcomes, quotes, 3)
