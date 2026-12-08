"""E07 #244–247: offline consistency, not an execution or staking model."""
from dataclasses import dataclass
from fractions import Fraction

from .spatial_exposure_qa import _identifier, _int

ONE = Fraction(1)
ZERO = Fraction(0)
MAX_TIME = 2**63 - 1


def _atoms(values):
    if (type(values) is not tuple or not 1 <= len(values) <= 64
            or len({_identifier(v) for v in values}) != len(values)):
        raise ValueError("unique bounded atoms required")
    return set(values)


def _event(event, universe):
    if type(event) is not frozenset or not event.issubset(universe):
        raise ValueError("event outside declared atomic space")
    return event


@dataclass(frozen=True)
class Mass:
    atom: str
    count: int


def _masses(rows):
    if type(rows) is not tuple or not 1 <= len(rows) <= 64 or any(type(r) is not Mass for r in rows):
        raise ValueError("bounded atomic masses required")
    _atoms(tuple(r.atom for r in rows))
    counts = {r.atom: _int(r.count, 0, 2**31 - 1) for r in rows}
    total = sum(counts.values())
    if not total:
        raise ValueError("empty measure")
    return {atom: Fraction(cnt, total) for atom, cnt in counts.items()}


def union_consistency(rows, *, a, b, claimed_union):
    """Signed gap of a supplied normalized union estimate vs atomic truth."""
    masses = _masses(rows)
    a, b = _event(a, masses), _event(b, masses)
    if type(claimed_union) is not Fraction or not ZERO <= claimed_union <= ONE:
        raise ValueError("exact probability required")
    # Inclusion–exclusion; does not add prices from overlapping markets.
    def mass(event):
        return sum((masses[x] for x in event), ZERO)

    expected = mass(a) + mass(b) - mass(a & b)
    return claimed_union - expected


def composite_fair_odds(rows, *, event):
    """Reciprocal of atomic probability for a no-refund binary payoff."""
    masses = _masses(rows)
    probability = sum((masses[x] for x in _event(event, masses)), ZERO)
    return ONE / probability if probability else None


@dataclass(frozen=True)
class BookSnapshot:
    event_key: str
    rules_key: str
    source_key: str
    observed_ms: int
    available_ms: int
    prices: tuple[tuple[str, int], ...]  # decimal odds in millionths


def book_distribution_gap(a, b, *, cutoff_ms, max_age_ms):
    """Total variation of separately normalized reciprocal-quote vectors."""
    cutoff = _int(cutoff_ms, 0, MAX_TIME)
    max_age = _int(max_age_ms, 0, MAX_TIME)
    if type(a) is not BookSnapshot or type(b) is not BookSnapshot:
        raise ValueError("two qualified books required")
    if (a.event_key != b.event_key or a.rules_key != b.rules_key or a.source_key == b.source_key
            or a.observed_ms != b.observed_ms):
        raise ValueError("books not comparable")

    def distribution(book):
        for key in (book.event_key, book.rules_key, book.source_key):
            _identifier(key)
        ts = _int(book.observed_ms, max(0, cutoff-max_age), cutoff)
        _int(book.available_ms, ts, cutoff)
        if type(book.prices) is not tuple or not 2 <= len(book.prices) <= 64:
            raise ValueError("bounded complete book required")
        _atoms(tuple(k for k, _ in book.prices))
        weights = {k: Fraction(1_000_000, _int(p, 1_000_001, 10**12)) for k, p in book.prices}
        total = sum(weights.values())
        return {k: v / total for k, v in weights.items()}

    p, q = distribution(a), distribution(b)
    if p.keys() != q.keys():
        raise ValueError("outcome spaces differ")
    return sum(abs(p[k]-q[k]) for k in p) / 2


@dataclass(frozen=True)
class SettlementPartition:
    event_key: str
    source_key: str
    available_ms: int
    rules: tuple[tuple[str, str], ...]


def settlement_partition_gap(a, b, *, universe, cutoff_ms):
    """Compare explicit WIN/LOSE/VOID atoms, not finality, bridge or token value."""
    cutoff = _int(cutoff_ms, 0, MAX_TIME)
    atoms = _atoms(universe)
    if (type(a) is not SettlementPartition or type(b) is not SettlementPartition
            or a.event_key != b.event_key or a.source_key == b.source_key):
        raise ValueError("two distinct policies on one event required")

    def table(policy):
        _identifier(policy.event_key)
        _identifier(policy.source_key)
        _int(policy.available_ms, 0, cutoff)
        if type(policy.rules) is not tuple or len(policy.rules) != len(atoms):
            raise ValueError("entire partition required")
        if _atoms(tuple(k for k, _ in policy.rules)) != atoms:
            raise ValueError("settlement atoms differ")
        if any(type(v) is not str or v not in {"WIN", "LOSE", "VOID"} for _, v in policy.rules):
            raise ValueError("unsupported settlement category")
        return dict(policy.rules)

    x, y = table(a), table(b)
    return tuple(sorted(k for k in atoms if x[k] != y[k]))
