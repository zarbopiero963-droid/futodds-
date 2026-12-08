"""Small operational guard for documented identifier and outcome semantics.

The universal dictionary remains a catalog. Matching a semantic role or key
namespace here never asserts that two inputs describe the same fixture,
have equivalent values, or are available at the same prediction cutoff.
"""
from __future__ import annotations

_IDENTIFIERS = {
    ("CSV", "id_betfair"): "betfair_event_id",
    ("PARQUET", "event_id"): "internal_futodds_match_id",
    ("API_PREMIUM", "fixture_id"): "internal_futodds_match_id",
    ("API_PREMIUM", "id_betfair"): "betfair_event_id",
}
_CSV_CANDIDATES = frozenset({"home", "away", "competition", "id_betfair"})


def shared_identifier_namespace(left: tuple[str, str], right: tuple[str, str]) -> str | None:
    """Return a known shared key namespace, not a row-level match decision."""
    namespace = _IDENTIFIERS.get(left)
    return namespace if namespace is not None and namespace == _IDENTIFIERS.get(right) else None


def require_prematch_same_fixture_candidate(source: str, field: str) -> None:
    """Reject result data and unqualified sources; a CSV candidate still needs PIT evidence."""
    if source != "CSV" or field not in _CSV_CANDIDATES:
        raise ValueError("This source field is not a same-fixture PRE-MATCH candidate.")
