"""E11 offline synthetic contract. No feed, model fit or certification.

Coordinates are (period, elapsed seconds within that period); intervals
include their start and exclude their end. Period durations are provided
explicitly, including stoppage time if modeled. Do not infer missing clocks.
"""
from fractions import Fraction


_MAX_PERIODS = 2
_MAX_DURATION = 90 * 60
_MAX_BINS = 240


def _integer(value):
    return type(value) is int


def _rate(value):
    if type(value) not in (int, Fraction) or not 0 <= value <= 1:
        raise ValueError("hazard must be exact and in [0,1]")
    return Fraction(value)


def first_goal(periods):
    """Deduce first-goal PMF from per-bin cause hazards conditional on survival.

    Each period contains contiguous (end_seconds, home_hazard, away_hazard)
    rows. Returned residual is no recorded first goal *by modeled horizon*.
    """
    if not isinstance(periods, (tuple, list)) or not 1 <= len(periods) <= _MAX_PERIODS:
        raise ValueError("provide one or two consecutive periods")
    survival = Fraction(1)
    masses = []
    end_by_period = []
    for period_number, rows in enumerate(periods, 1):
        if not isinstance(rows, (tuple, list)) or not rows or len(rows) + len(masses) > _MAX_BINS:
            raise ValueError("missing/oversized period")
        start = 0
        for row in rows:
            if not isinstance(row, (tuple, list)) or len(row) != 3:
                raise ValueError("malformed period bin")
            end, home, away = row
            if not _integer(end) or not start < end <= _MAX_DURATION:
                raise ValueError("bin ends must increase within period")
            home, away = _rate(home), _rate(away)
            if home + away > 1:
                raise ValueError("competing hazards exceed one")
            masses.append((period_number, start, end, survival * home, survival * away))
            survival *= 1 - home - away
            start = end
        end_by_period.append(start)
    return {
        "bins": tuple(masses), "no_goal_by_horizon": survival,
        "duration_by_period": tuple(end_by_period),
        "corner": "NOT_TESTED", "cards": "NOT_TESTED",
        "scope": "SYNTHETIC_OFFLINE_ONLY",
    }


def classify_record(projection, *, event_label=None, event_clock=None,
                    followup_until=None, complete_goal_feed=False):
    """Classify a first-goal label already attested by the fixture producer.

    A known goal is accepted only before the followup boundary. Without a
    trustworthy goal feed, absence of an event cannot be treated as evidence
    of event-free followup, much less as an observed match with no first goal.
    """
    durations = projection["duration_by_period"]

    def clock(value, end_allowed=False):
        if (not isinstance(value, tuple) or len(value) != 2 or
            not all(map(_integer, value)) or not 1 <= value[0] <= len(durations)):
            raise ValueError("invalid period coordinate")
        number, elapsed = value
        limit = durations[number - 1]
        if not (0 <= elapsed <= limit if end_allowed else 0 <= elapsed < limit):
            raise ValueError("clock outside period")
        return value

    if type(complete_goal_feed) is not bool:
        raise ValueError("completeness must be explicit boolean")
    boundary = clock(followup_until, end_allowed=True) if followup_until is not None else None
    if event_label is None and event_clock is not None:
        return "NOT_TESTED_MISSING_EVENT_LABEL"
    if event_label is not None:
        if event_label not in ("HOME", "AWAY"):
            raise ValueError("unknown first-goal label")
        if event_clock is None:
            return "NOT_TESTED_MISSING_EVENT_TIME"
        observed = clock(event_clock)
        if boundary is None:
            return "NOT_TESTED_MISSING_FOLLOWUP"
        if observed >= boundary:
            raise ValueError("event not inside observed followup")
        if not complete_goal_feed:
            return "NOT_TESTED_INCOMPLETE_GOAL_FEED"
        return "OBSERVED_FIRST_GOAL"
    if boundary is None:
        return "NOT_TESTED_MISSING_FOLLOWUP"
    if not complete_goal_feed:
        return "NOT_TESTED_INCOMPLETE_GOAL_FEED"
    if boundary == (len(durations), durations[-1]):
        return "NO_GOAL_BY_HORIZON"
    if boundary == (1, 0):
        return "NOT_TESTED_NO_EXPOSURE"
    return "RIGHT_CENSORED"
