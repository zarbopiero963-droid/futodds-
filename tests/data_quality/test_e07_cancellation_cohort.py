from dataclasses import replace
from datetime import UTC, datetime, timedelta
from fractions import Fraction
import random

import pytest

from futodds.science.cancellation_cohort_qa import QuoteLife, early_cancellation_share

T0 = datetime(2026, 1, 1, tzinfo=UTC)
US = timedelta(microseconds=1)


def row(i=0, kind="CANCEL", delay=2):
    origin = T0 + i * US
    return QuoteLife("fixture", str(i), origin, origin + 10 * US, origin + 11 * US,
                     kind, None if kind is None else origin + delay * US)


def score(rows, horizon=3):
    return early_cancellation_share(rows, series="fixture", horizon=horizon * US,
                                    cutoff=T0 + 100 * US)


def test_reference_partition_by_event_and_duration():
    rng = random.Random(238)
    for _ in range(150):
        records = [row(i, rng.choice(("CANCEL", "FILL", "CHANGE", "EXPIRE", None)),
                       rng.randrange(11)) for i in range(30)]
        bins = [set() for _ in range(11)]
        for i, record in enumerate(records):
            if record.first_event == "CANCEL":
                bins[(record.first_event_time - record.added) // US].add(i)
        for h in range(1, 11):
            assert score(tuple(records), horizon=h) == Fraction(len(set.union(*bins[:h + 1])), 30)


def test_boundary_no_event_and_competing_events_are_distinct():
    records = (row(0, "CANCEL", 3), row(1, "CANCEL", 4), row(2, None),
               row(3, "FILL", 2), row(4, "CHANGE", 1), row(5, "EXPIRE", 0))
    assert score(records) == Fraction(1, 6)
    assert score((row(0, None),)) == 0


@pytest.mark.parametrize("changes", [
    {"series": "wrong"}, {"event_key": ""}, {"event_key": "0"},
    {"observed_through": T0 + 4 * US}, {"available_at": T0 + 11 * US},
    {"available_at": T0 + 101 * US}, {"added": T0.replace(tzinfo=None)},
    {"first_event": None}, {"first_event_time": None},
    {"first_event": "PARTIAL_CANCEL"}, {"first_event_time": T0 + US},
    {"first_event_time": T0 + 20 * US},
])
def test_bad_provenance_fields_fail_closed(changes):
    # Second record starts at +2 and becomes available at +13.
    with pytest.raises(ValueError):
        score((row(0), replace(row(2), **changes)))


def test_empty_cohort_and_zero_horizon_rejected():
    with pytest.raises(ValueError):
        score(())
    with pytest.raises(ValueError):
        score((row(),), horizon=0)
