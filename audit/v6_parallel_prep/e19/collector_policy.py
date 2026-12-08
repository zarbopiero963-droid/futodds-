"""Offline collector policy. No endpoint, credentials, I/O or dispatch."""
from collections import deque
import re

KINDS = {"REQUESTED", "THROTTLED", "TRANSIENT", "VERIFIED", "REJECTED"}
MAX_ATTEMPTS = 3


def plan(key, journal, now, cap, window):
    """Use one complete validated journal per quota domain.

    REQUESTED is a durable reservation, not proof of dispatch. Unanswered
    attempts remain blocked pending reconciliation. Throttle cooling is global.
    Times use caller-attested integer epoch seconds; no rolling clock guesses.
    """
    if any(type(x) is not int or x < 1 for x in (cap, window, now)):
        raise ValueError("positive real integer policy required")
    if type(journal) not in (list, tuple) or len(journal) > 10_000:
        raise ValueError("journal exceeds offline bound")
    latest = 0
    cooldown = 0
    stamps = deque()
    jobs = {}
    for entry in journal:
        if type(entry) is not tuple or len(entry) != 4:
            raise ValueError("journal record must contain key, kind, event time and value")
        target, kind, at, value = entry
        if not isinstance(target, str) or not re.fullmatch(r"[a-z0-9_-]{1,80}", target):
            raise ValueError("invalid collection key")
        if type(at) is not int or not latest <= at <= now or type(kind) is not str or kind not in KINDS:
            raise ValueError("invalid journal event")
        latest = at
        status, attempts, due = jobs.get(target, ("NEW", 0, 0))
        if kind == "REQUESTED":
            while stamps and stamps[0] <= at - window:
                stamps.popleft()
            if (value is not None or status not in {"NEW", "THROTTLED", "TRANSIENT"}
                or attempts >= MAX_ATTEMPTS or at < max(due, cooldown)
                or len(stamps) >= cap):
                raise ValueError("ineligible reservation")
            stamps.append(at)
            jobs[target] = (kind, attempts+1, 0)
        elif status != "REQUESTED":
            raise ValueError("outcome without open reservation")
        elif kind in {"THROTTLED", "TRANSIENT"}:
            if type(value) is not int or not 1 <= value <= 86400:
                raise ValueError("explicit bounded delay required")
            due = at + max(2**attempts, value)
            if kind == "THROTTLED":
                cooldown = max(cooldown, due)
            jobs[target] = (kind, attempts, due)
        else:
            if kind == "VERIFIED":
                if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value):
                    raise ValueError("receipt digest required")
            elif value is not None:
                raise ValueError("unexpected rejection value")
            jobs[target] = (kind, attempts, 0)
    if not isinstance(key, str) or not re.fullmatch(r"[a-z0-9_-]{1,80}", key):
        raise ValueError("invalid collection key")
    status, attempts, due = jobs.get(key, ("NEW", 0, 0))
    if status in {"VERIFIED", "REJECTED", "REQUESTED"}:
        return status, None
    if attempts >= MAX_ATTEMPTS:
        return "EXHAUSTED", None
    while stamps and stamps[0] <= now - window:
        stamps.popleft()
    quota = stamps[0] + window if len(stamps) >= cap else 0
    when = max(due, cooldown, quota)
    return ("DEFERRED", when) if when > now else ("ELIGIBLE_OFFLINE", now)
