from dataclasses import replace
from fractions import Fraction
from itertools import combinations, product

import pytest

from futodds.science.feed_latency_qa import (
    TickSample, TimedReceipt, Timing, delay_interval, late_share_bounds, observed_update_rate,
)
from futodds.science.market_consistency_qa import (
    BookSnapshot, Mass, SettlementPartition, book_distribution_gap, composite_fair_odds,
    settlement_partition_gap, union_consistency,
)

KEYS = ("a", "b", "c")
EVENTS = tuple(frozenset(s) for n in range(4) for s in combinations(KEYS, n))


def test_atomic_market_identities_against_integer_replication():
    for counts in product(range(3), repeat=3):
        urn = tuple(k for k, n in zip(KEYS, counts, strict=True) for _ in range(n))
        if not urn:
            continue
        rows = tuple(Mass(k, n) for k, n in zip(KEYS, counts, strict=True))
        for a, b in product(EVENTS, repeat=2):
            n = sum(atom in a or atom in b for atom in urn)
            assert union_consistency(rows, a=a, b=b, claimed_union=Fraction(1, 3)) == (
                Fraction(len(urn)-3*n, 3*len(urn))
            )
            fair = composite_fair_odds(rows, event=a | b)
            if n:
                assert fair * n == len(urn)
            else:
                assert fair is None


@pytest.mark.parametrize("rows,event", [
    ((Mass("a", 0),), frozenset({"a"})),
    ((Mass("a", 2), Mass("a", 3)), frozenset({"a"})),
    ((Mass("a", 2),), frozenset({"b"})),
    ((Mass("a", True),), frozenset({"a"})),
])
def test_bad_event_space_or_mass_rejected(rows, event):
    with pytest.raises(ValueError):
        composite_fair_odds(rows, event=event)


def book(source, odds):
    return BookSnapshot("match", "settlement", source, 8, 9,
                        tuple(zip(KEYS, (x*1_000_000 for x in odds), strict=True)))


def test_quote_gap_agrees_with_supremum_over_all_events():
    for x, y in product(product(range(2, 5), repeat=3), repeat=2):
        a, b = book("one", x), book("two", y)
        # Exact denominator clearing for each complete book, independent of reciprocal sums.
        w = [x[(i+1)%3] * x[(i+2)%3] for i in range(3)]
        v = [y[(i+1)%3] * y[(i+2)%3] for i in range(3)]
        contrasts = [w[i]*sum(v)-v[i]*sum(w) for i in range(3)]
        expected = max(abs(sum(contrasts[KEYS.index(k)] for k in e)) for e in EVENTS)
        assert book_distribution_gap(a, b, cutoff_ms=10, max_age_ms=2) == (
            Fraction(expected, sum(w)*sum(v))
        )


@pytest.mark.parametrize("changes", [
    {"rules_key": "other"}, {"event_key": "other"}, {"source_key": "one"}, {"available_ms": 11},
    {"observed_ms": 7}, {"prices": (("a", 2_000_000), ("different", 2_000_000))},
])
def test_quote_gap_rejects_noncomparable_books(changes):
    a, b = book("one", (2, 2, 2)), book("two", (2, 2, 2))
    with pytest.raises(ValueError):
        book_distribution_gap(a, replace(b, **changes), cutoff_ms=10, max_age_ms=5)


def test_settlement_disagreement_by_one_hot_symmetric_difference():
    categories = ("WIN", "LOSE", "VOID")
    for x, y in product(product(categories, repeat=3), repeat=2):
        a = SettlementPartition("m", "one", 9, tuple(zip(KEYS, x, strict=True)))
        b = SettlementPartition("m", "two", 9, tuple(zip(KEYS, y, strict=True)))
        changed = set(a.rules) ^ set(b.rules)
        expected = tuple(k for k in KEYS if any(atom == k for atom, _ in changed))
        assert settlement_partition_gap(a, b, universe=KEYS, cutoff_ms=10) == expected
    with pytest.raises(ValueError):
        settlement_partition_gap(a, replace(b, rules=b.rules[:-1]), universe=KEYS, cutoff_ms=10)
    with pytest.raises(ValueError):
        settlement_partition_gap(a, replace(b, available_ms=11), universe=KEYS, cutoff_ms=10)


def test_delay_by_enumeration():
    for signed_delay, e in product(range(-6, 9), range(6)):
        observed = Timing(20, 20+signed_delay, e)
        options = [d for d in range(30) if abs(d-signed_delay) <= e]
        if options:
            assert delay_interval(observed, cutoff_ms=60) == (min(options), max(options))
        else:
            with pytest.raises(ValueError):
                delay_interval(observed, cutoff_ms=60)


def test_delay_availability_bound():
    with pytest.raises(ValueError):
        delay_interval(Timing(20, 22, 3), cutoff_ms=24)


def test_late_share_bounds_by_all_realizations_and_strict_threshold():
    counts = tuple((d, e) for d in range(1, 5) for e in range(0, 3))
    for combo in product(counts, repeat=2):
        rows = tuple(TimedReceipt("s", 4+i, Timing(8, 8+d, e)) for i, (d, e) in enumerate(combo))
        options = [[x for x in range(8) if abs(d-x) <= e] for d, e in combo]
        for threshold in (0, 2, 4):
            real = [sum(x > threshold for x in path) for path in product(*options)]
            assert late_share_bounds(rows, cutoff_ms=14, threshold_ms=threshold, first=4, last=5) == (
                Fraction(min(real), 2), Fraction(max(real), 2)
            )
    with pytest.raises(ValueError):
        late_share_bounds((rows[0], rows[0]), cutoff_ms=14, threshold_ms=1, first=4, last=5)


def test_sample_grid_update_rate_matches_equal_run_boundaries():
    from itertools import groupby

    for seq in product((1, 2, 3), repeat=5):
        rows = tuple(TickSample("s", 10+i*250, 12+i*250, x) for i, x in enumerate(seq))
        expected = len(list(groupby(seq))) - 1
        assert observed_update_rate(rows, begin_ms=10, end_ms=1010, step_ms=250, cutoff_ms=1100) == expected
    for bad in (rows[:-1], (*rows[:-1], rows[-2]), (*rows[:-1], replace(rows[-1], available_ms=1101))):
        with pytest.raises(ValueError):
            observed_update_rate(bad, begin_ms=10, end_ms=1010, step_ms=250, cutoff_ms=1100)
