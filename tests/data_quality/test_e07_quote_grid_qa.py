from dataclasses import replace
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from itertools import product
from math import prod
from random import Random

import pytest

from futodds.science.quote_grid_qa import BackQuote, QuoteScope, scan_three_way, scan_two_way

SCOPE = QuoteScope("fixture-a", "one-market", "FT", "rule-a",
                   datetime(2026, 1, 1, 15, tzinfo=timezone.utc))


@pytest.mark.hard
@pytest.mark.parametrize("scanner,n", [(scan_two_way, 2), (scan_three_way, 3)])
def test_random_grid_against_exhaustive_integer_oracle(scanner, n):
    rng = Random(78337 + n)
    outcomes = tuple(str(i) for i in range(n))
    for _ in range(160):
        grid = [[rng.randrange(101, 501) for _ in range(3)] for _ in outcomes]
        offers = [
            BackQuote(SCOPE, o, str(j), f"{p // 100}.{p % 100:02d}")
            for o, prices in zip(outcomes, grid) for j, p in enumerate(prices)
        ]
        # In a scaled odd vector p, classify sign from common denominator products.
        candidates = [Fraction(100 * sum(prod(p[:i] + p[i + 1:]) for i in range(n)), prod(p))
                      for p in product(*grid)]
        expected = min(candidates)
        actual = scanner(SCOPE, outcomes, reversed(offers))
        assert actual.implied_sum == expected
        assert actual.classification == {
            -1: "THEORETICAL_UNDERROUND", 0: "FAIR_THRESHOLD", 1: "OVERROUND",
        }[(expected > 1) - (expected < 1)]


@pytest.mark.hard
@pytest.mark.parametrize("scanner,values", [(scan_two_way, ("2", "2")),
                                            (scan_three_way, ("2", "3", "6"))])
def test_exact_break_even_and_near_threshold(scanner, values):
    outcomes = tuple(str(i) for i in range(len(values)))
    quotes = [BackQuote(SCOPE, o, "src", p) for o, p in zip(outcomes, values)]
    assert scanner(SCOPE, outcomes, quotes).classification == "FAIR_THRESHOLD"
    improved = [replace(quotes[0], decimal_odds="2.000000000001"), *quotes[1:]]
    assert scanner(SCOPE, outcomes, improved).classification == "THEORETICAL_UNDERROUND"


@pytest.mark.parametrize("change", ["duplicate", "missing", "unknown", "rules", "time", "float", "one", "nan", "wrong-width"])
def test_scanner_rejects_noncomparable_or_invalid_offers(change):
    original = BackQuote(SCOPE, "yes", "src", "2.01")
    quotes = [original, BackQuote(SCOPE, "no", "src", "2.01")]
    outcomes = ("yes", "no")
    if change == "duplicate":
        quotes.append(original)
    elif change == "missing":
        quotes.pop()
    elif change == "unknown":
        quotes[0] = replace(original, outcome="other")
    elif change == "rules":
        quotes[0] = replace(original, scope=replace(SCOPE, settlement_rule="rule-b"))
    elif change == "time":
        quotes[0] = replace(original, scope=replace(SCOPE, snapshot_utc=SCOPE.snapshot_utc + timedelta(seconds=1)))
    elif change in {"float", "one", "nan"}:
        quotes[0] = replace(original, decimal_odds={"float": 2.01, "one": "1", "nan": "NaN"}[change])
    elif change == "wrong-width":
        outcomes += ("other",)
    with pytest.raises(ValueError):
        scan_two_way(SCOPE, outcomes, quotes)
