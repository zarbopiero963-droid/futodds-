"""E11 synthetic time/availability receipt contract for corner and card counts.

Event coordinates are period-local seconds. [earliest, latest_exclusive) encodes
event timing uncertainty and must not cross a period boundary. The as-of receipt
clock and stadium clock are independent. Upstream availability/coverage truth
is never established by these offline checks.
"""
from dataclasses import dataclass

_MAX_RECEIPTS = 512
_MAX_DURATION = 90 * 60


@dataclass(frozen=True)
class ReceiptScope:
    """Caller-attested feed namespace and opaque fixture identity."""

    source_key: str
    match_key: str


@dataclass(frozen=True)
class EventReceipt:
    event_key: str
    kind: str
    side: str
    period: int
    earliest: int
    latest_exclusive: int
    available_at: int
    scope: ReceiptScope


@dataclass(frozen=True)
class CoverageReceipt:
    kind: str
    through: tuple[int, int]
    available_at: int
    scope: ReceiptScope


def _integer(name, value, low, high=None):
    if type(value) is not int or value < low or (high is not None and value > high):
        raise ValueError(f"{name} must be a bounded integer")
    return value


def _scope(value):
    if (type(value) is not ReceiptScope
            or any(type(key) is not str or not 1 <= len(key) <= 128 or not key.strip()
                   for key in (value.source_key, value.match_key))):
        raise ValueError("receipt requires feed and match identity")
    return value


def corner_card_asof(durations, kind, events, coverage, *, scope, observation, as_of):
    """Classify one family, separately from first-goal labels.

    Event receipt clock inclusively admits available_at <= as_of. Occurrence
    clock is strict relative to observation. Coverage must be attested by a
    visible, same-scope and same-family receipt and is assumed to start at (1, 0). A coverage
    receipt asserts continuity, not event absence by itself. HOME/AWAY are
    labels from the fixture, not inferred. CARD is an occurrence, not booking
    points; mapping event types to market-settlement rules is out of scope.
    """
    if type(durations) is not tuple or not 1 <= len(durations) <= 2:
        raise ValueError("one/two period durations required")
    for d in durations:
        _integer("period duration", d, 1, _MAX_DURATION)
    if kind not in ("CORNER", "CARD"):
        raise ValueError("only CORNER/CARD supported")
    _integer("as_of", as_of, 0)
    target_scope = _scope(scope)

    def time(coord):
        if type(coord) is not tuple or len(coord) != 2:
            raise ValueError("invalid period coordinate")
        number = _integer("period", coord[0], 1, len(durations))
        _integer("elapsed seconds", coord[1], 0, durations[number-1])
        return coord

    boundary = time(observation)
    # End of period and start of next period are one exposure boundary.
    if boundary[0] > 1 and boundary[1] == 0:
        boundary = (boundary[0]-1, durations[boundary[0]-2])
    if type(events) not in (tuple, list) or type(coverage) not in (tuple, list):
        raise ValueError("receipts must be bounded sequences")
    if len(events) + len(coverage) > _MAX_RECEIPTS:
        raise ValueError("too many receipts for offline contract")

    confirmed_through = (1, 0)
    for receipt in coverage:
        if type(receipt) is not CoverageReceipt:
            raise ValueError("malformed coverage receipt")
        if _integer("coverage availability", receipt.available_at, 0) > as_of:
            continue
        if _scope(receipt.scope) != target_scope:
            continue
        if receipt.kind not in ("CORNER", "CARD"):
            raise ValueError("unknown coverage family")
        if receipt.kind == kind:
            confirmed_through = max(confirmed_through, time(receipt.through))

    def result(status, counts=None, possible_first=()):
        side = possible_first[0] if len(possible_first) == 1 else None
        return {"kind": kind, "status": status, "counts": counts, "first_side": side,
                "possible_first_sides": possible_first, "scope": "SYNTHETIC_OFFLINE_ONLY"}

    unique = {}
    for receipt in events:
        if type(receipt) is not EventReceipt:
            raise ValueError("malformed event receipt")
        if _integer("event availability", receipt.available_at, 0) > as_of:
            continue
        if _scope(receipt.scope) != target_scope:
            continue
        if receipt.kind not in ("CORNER", "CARD"):
            raise ValueError("unknown event family")
        if receipt.kind != kind:
            continue
        if (type(receipt.event_key) is not str or not 1 <= len(receipt.event_key) <= 128
                or receipt.side not in ("HOME", "AWAY")):
            raise ValueError("event requires an opaque key and an attested side")
        number = _integer("event period", receipt.period, 1, len(durations))
        lo = _integer("event earliest", receipt.earliest, 0, durations[number-1] - 1)
        hi = _integer("event latest", receipt.latest_exclusive, lo + 1, durations[number-1])
        payload = (number, lo, hi, receipt.side)
        old = unique.setdefault(receipt.event_key, payload)
        if old != payload:
            return result("NOT_TESTED_CONFLICTING_EVENT_KEYS")

    if boundary == (1, 0):
        return result("NOT_TESTED_NO_EXPOSURE")
    if confirmed_through < boundary:
        return result("NOT_TESTED_INCOMPLETE_ASOF_COVERAGE")
    admitted = []
    for period, earliest, upper, side in unique.values():
        if (period, earliest) >= boundary:
            continue
        if (period, upper) > boundary:
            return result("NOT_TESTED_INTERVAL_CROSSES_CUTOFF")
        admitted.append((period, earliest, upper, side))
    if not admitted:
        return result("NO_EVENTS_IN_COVERED_PREFIX", {"HOME": 0, "AWAY": 0})
    counts = {side: sum(r[3] == side for r in admitted) for side in ("HOME", "AWAY")}
    earliest_period = min(r[0] for r in admitted)
    first_candidates = [r for r in admitted if r[0] == earliest_period]
    min_last = min(r[2] - 1 for r in first_candidates)
    possible_first = tuple(sorted({r[3] for r in first_candidates if r[1] <= min_last}))
    return result("COUNTS_OBSERVED" if len(possible_first) == 1 else "FIRST_SIDE_AMBIGUOUS",
                  counts, possible_first)
