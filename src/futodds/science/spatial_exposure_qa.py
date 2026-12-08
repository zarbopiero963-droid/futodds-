"""E07 candidate passing and spatial summaries on qualified historical events."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from math import hypot


def _identifier(value: str) -> str:
    if type(value) is not str or value != value.strip() or not value:
        raise ValueError("nonempty canonical identifier required")
    return value


def _int(value: int, lo: int, hi: int) -> int:
    if type(value) is not int or not lo <= value <= hi:
        raise ValueError("wrong unit, type or measurement range")
    return value


def completed_pass_graph(
    events: tuple[tuple[str, str, str], ...], *, roster: frozenset[str],
) -> dict[tuple[str, str], int]:
    """Unique completed events (event id, passer id, receiver id) for one side."""
    if type(roster) is not frozenset or not roster:
        raise ValueError("roster required")
    for player in roster:
        _identifier(player)
    found: set[str] = set()
    counts: Counter[tuple[str, str]] = Counter()
    for event_id, origin, target in events:
        if (_identifier(event_id) in found or _identifier(origin) not in roster
                or _identifier(target) not in roster or origin == target):
            raise ValueError("duplicate event or invalid completed pass endpoints")
        found.add(event_id)
        counts[origin, target] += 1
    return dict(counts)


@dataclass(frozen=True)
class Pitch:
    """Coordinates are integer centimetres, +x toward opposition goal."""
    length_cm: int
    width_cm: int

    def __post_init__(self):
        _int(self.length_cm, 9000, 12000)
        _int(self.width_cm, 4500, 9000)

    def coordinates(self, x: int, y: int) -> tuple[int, int]:
        return _int(x, 0, self.length_cm), _int(y, 0, self.width_cm)

    def third(self, x: int) -> int:
        return min(2, 3 * _int(x, 0, self.length_cm) // self.length_cm)


@dataclass(frozen=True)
class ControlSpan:
    start_ms: int
    end_ms: int
    state: str
    x_cm: int | None = None
    y_cm: int | None = None


def _owned(
    pitch: Pitch, spans: tuple[ControlSpan, ...], start_ms: int, end_ms: int,
) -> tuple[tuple[int, int, int], ...]:
    right = _int(start_ms, 0, 2**31 - 1)
    end_ms = _int(end_ms, right + 1, 2**31 - 1)
    result = []
    for span in spans:
        left = _int(span.start_ms, right, right)
        right = _int(span.end_ms, left + 1, end_ms)
        if span.state == "OWNED":
            x, y = pitch.coordinates(span.x_cm, span.y_cm)
            result.append((right - left, x, y))
        elif span.state not in ("OTHER", "DEAD") or span.x_cm is not None or span.y_cm is not None:
            raise ValueError("unknown control or ambiguous coordinates")
    if right != end_ms:
        raise ValueError("tracking window not fully covered")
    return tuple(result)


def spatial_possession(
    pitch: Pitch, spans: tuple[ControlSpan, ...], *, start_ms: int, end_ms: int,
) -> tuple[Fraction, Fraction, Fraction]:
    """Share of owned duration by third, conditional on nonzero owned duration."""
    counts = [0, 0, 0]
    for ms, x, _ in _owned(pitch, spans, start_ms, end_ms):
        counts[pitch.third(x)] += ms
    duration = sum(counts)
    if not duration:
        raise ValueError("no owned duration")
    return Fraction(counts[0], duration), Fraction(counts[1], duration), Fraction(counts[2], duration)


def attacking_third_touch_share(
    pitch: Pitch, team_x_cm: tuple[int, ...], opponent_x_cm: tuple[int, ...]
) -> Fraction:
    """Field tilt on equivalent touch definitions, each side facing +x."""
    a = sum(pitch.third(x) == 2 for x in team_x_cm)
    b = sum(pitch.third(x) == 2 for x in opponent_x_cm)
    if not a + b:
        raise ValueError("no attacking-third touch for either side")
    return Fraction(a, a + b)


def central_zone_control(
    pitch: Pitch, spans: tuple[ControlSpan, ...], *, start_ms: int, end_ms: int,
    depth_cm: int, half_width_cm: int,
) -> Fraction:
    """Owned-time fraction inside a stated central rectangle by the far goal."""
    depth = _int(depth_cm, 1, pitch.length_cm)
    half_width = _int(half_width_cm, 1, pitch.width_cm // 2)
    owned = _owned(pitch, spans, start_ms, end_ms)
    total = sum(ms for ms, _, _ in owned)
    if not total:
        raise ValueError("no owned duration")
    inside = sum(ms for ms, x, y in owned
                 if x >= pitch.length_cm-depth and abs(2*y-pitch.width_cm) <= 2*half_width)
    return Fraction(inside, total)


def progressive_pass_gain_cm(
    pitch: Pitch, origin: tuple[int, int], target: tuple[int, int],
) -> tuple[float, bool]:
    """Gain toward the opposing goal centre and Wyscout-style threshold flag."""
    x0, y0 = pitch.coordinates(*origin)
    x1, y1 = pitch.coordinates(*target)
    left0, left1 = 2*x0 < pitch.length_cm, 2*x1 < pitch.length_cm
    threshold = 3000 if left0 and left1 else 1000 if not left0 and not left1 else 1500
    d0 = hypot(pitch.length_cm - x0, pitch.width_cm / 2 - y0)
    d1 = hypot(pitch.length_cm - x1, pitch.width_cm / 2 - y1)
    # Decide exact equality without subtracting nearly equal floating distances:
    # sqrt(A)-sqrt(B)>=t iff A-B-t²>=0 and (A-B-t²)²>=4t²B.
    a = (2 * (pitch.length_cm-x0))**2 + (pitch.width_cm-2*y0)**2
    b = (2 * (pitch.length_cm-x1))**2 + (pitch.width_cm-2*y1)**2
    t = 2 * threshold
    delta = a-b-t*t
    return d0-d1, delta >= 0 and delta*delta >= 4*t*t*b
