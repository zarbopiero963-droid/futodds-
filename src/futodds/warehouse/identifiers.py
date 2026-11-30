"""Distinct identifier namespaces for FUTODDS PRE-MATCH sources.

Correction PL9-IDNS-001 (2026-11-30, Europe/Rome CET):

CSV ``id_betfair`` is a Betfair event identifier. Parquet ``event_id`` is a
*legacy column name* whose values are the internal Futodds match id, equal to
API ``fixture_id``. These namespaces must never be treated as the same id
space, even when a numeric value happens to coincide.

Archive evidence (2025-09-26, Atletico GO vs America MG):

- parquet.event_id = 9568409
- api.fixture_id   = 9568409
- csv.id_betfair   = 34759166
- api.id_betfair   = 34759166

API ``data.event_id`` / ``data[].event_id`` is an overloaded field name
(legacy fixture alias on some list endpoints; Betfair event id on Betfair
odds endpoints) and is not assigned a single namespace.
"""
from __future__ import annotations

from typing import Any, Iterable

INTERNAL_FUTODDS_MATCH_ID = "internal_futodds_match_id"
BETFAIR_EVENT_ID = "betfair_event_id"
BET365_ID = "bet365_id"
OVERLOADED_UNASSIGNED = "overloaded_unassigned"

# Canonical field references (source.field).
NAMESPACE_MEMBERS: dict[str, frozenset[str]] = {
    INTERNAL_FUTODDS_MATCH_ID: frozenset(
        {
            "parquet.event_id",
            "api.fixture_id",
            "api.data.fixture_id",
            "api.data[].fixture_id",
        }
    ),
    BETFAIR_EVENT_ID: frozenset(
        {
            "csv.id_betfair",
            "api.id_betfair",
            "api.data.id_betfair",
            "api.data[].id_betfair",
        }
    ),
    BET365_ID: frozenset({"parquet.bet365_id"}),
    OVERLOADED_UNASSIGNED: frozenset(
        {
            "api.data.event_id",
            "api.data[].event_id",
            "api.data[].eventId",
        }
    ),
}

# Values verified on the 2025-09-26 Betfair-listed archive match.
ARCHIVE_ATLETICO_GO_FIXTURE_ID = "9568409"
ARCHIVE_ATLETICO_GO_ID_BETFAIR = "34759166"
ARCHIVE_MACCABI_FIXTURE_ID = "10730319"
ARCHIVE_MACCABI_ID_BETFAIR = ""

ALIASES = {
    "event_id": "parquet.event_id",  # WARNING: parquet column name is legacy
    "parquet.event_id": "parquet.event_id",
    "fixture_id": "api.fixture_id",
    "api.fixture_id": "api.fixture_id",
    "data.fixture_id": "api.data.fixture_id",
    "data[].fixture_id": "api.data[].fixture_id",
    "id_betfair": "csv.id_betfair",
    "csv.id_betfair": "csv.id_betfair",
    "data.id_betfair": "api.data.id_betfair",
    "data[].id_betfair": "api.data[].id_betfair",
    "data.event_id": "api.data.event_id",
    "data[].event_id": "api.data[].event_id",
    "data[].eventId": "api.data[].eventId",
    "bet365_id": "parquet.bet365_id",
}


def canonicalize(field_ref: str) -> str:
    key = field_ref.strip()
    return ALIASES.get(key, key)


def namespace_of(field_ref: str) -> str | None:
    canon = canonicalize(field_ref)
    for ns, members in NAMESPACE_MEMBERS.items():
        if canon in members or field_ref in members:
            return ns
    return None


def same_namespace(left: str, right: str) -> bool:
    a, b = namespace_of(left), namespace_of(right)
    if a is None or b is None:
        return False
    if a == OVERLOADED_UNASSIGNED or b == OVERLOADED_UNASSIGNED:
        return False
    return a == b


def _norm_id(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def assert_legal_verified_exact_link(left_field: str, right_field: str) -> str:
    """Return the shared namespace, or raise if the link would cross namespaces."""
    ns_l, ns_r = namespace_of(left_field), namespace_of(right_field)
    if ns_l == OVERLOADED_UNASSIGNED or ns_r == OVERLOADED_UNASSIGNED:
        raise ValueError(
            f"illegal VERIFIED_EXACT link {left_field} <-> {right_field}: "
            "API event_id is an overloaded field name and has no single namespace"
        )
    if ns_l is None or ns_r is None:
        raise ValueError(
            f"illegal VERIFIED_EXACT link {left_field} <-> {right_field}: "
            "one or both fields have no assigned identifier namespace"
        )
    if ns_l != ns_r:
        raise ValueError(
            f"illegal cross-namespace VERIFIED_EXACT link {left_field} ({ns_l}) "
            f"<-> {right_field} ({ns_r})"
        )
    return ns_l


def reject_cross_namespace_id_collision(
    *,
    id_betfair: Any,
    event_id: Any,
    fixture_id: Any | None = None,
) -> dict[str, Any]:
    """Inspect a (id_betfair, event_id[, fixture_id]) triple.

    Values in different namespaces are never treated as the same identifier,
    including the case where the numeric strings happen to be equal.
    """
    bf = _norm_id(id_betfair)
    ev = _norm_id(event_id)
    fx = _norm_id(fixture_id) if fixture_id is not None else ev
    if ev and fx and ev != fx:
        raise ValueError(
            f"parquet.event_id {ev} and api.fixture_id {fx} disagree; "
            f"both belong to {INTERNAL_FUTODDS_MATCH_ID}"
        )
    if bf and ev and bf == ev:
        raise ValueError(
            "cross-namespace ID collision rejected: csv.id_betfair equals "
            f"parquet.event_id/api.fixture_id ({bf}). These namespaces are distinct; "
            "a numeric coincidence is not identity."
        )
    return {
        "id_betfair": bf or None,
        "event_id": ev or None,
        "fixture_id": fx or None,
        "id_betfair_namespace": BETFAIR_EVENT_ID,
        "event_id_namespace": INTERNAL_FUTODDS_MATCH_ID,
        "fixture_id_namespace": INTERNAL_FUTODDS_MATCH_ID,
        "event_id_equals_fixture_id": bool(ev) and ev == fx,
        "id_betfair_equals_event_id": False if not (bf and ev) else bf == ev,
        "cross_namespace_collision": False,
        "same_identity": False,
    }


def archive_atletico_go_ids() -> dict[str, str]:
    return {
        "fixture_id": ARCHIVE_ATLETICO_GO_FIXTURE_ID,
        "parquet.event_id": ARCHIVE_ATLETICO_GO_FIXTURE_ID,
        "id_betfair": ARCHIVE_ATLETICO_GO_ID_BETFAIR,
    }


def known_illegal_links() -> tuple[tuple[str, str], ...]:
    """Pairs that must never be recorded as VERIFIED_EXACT."""
    return (
        ("csv.id_betfair", "parquet.event_id"),
        ("csv.id_betfair", "api.fixture_id"),
        ("csv.id_betfair", "api.data.fixture_id"),
        ("csv.id_betfair", "api.data.event_id"),
        ("api.data.id_betfair", "parquet.event_id"),
        ("api.data.id_betfair", "api.fixture_id"),
        ("parquet.event_id", "api.data.event_id"),
        ("api.fixture_id", "api.data.event_id"),
    )


def assert_dictionary_links_respect_namespaces(links: Iterable[dict[str, Any]]) -> None:
    """Fail if a recorded dictionary link crosses identifier namespaces."""
    for link in links:
        cls = link.get("class") or link.get("equivalence")
        if cls != "VERIFIED_EXACT":
            continue
        fields: list[str] = []
        if link.get("csv_field"):
            fields.append(f"csv.{link['csv_field']}" if not str(link["csv_field"]).startswith(("csv.", "api.", "parquet.")) else str(link["csv_field"]))
        if link.get("parquet_field"):
            pf = str(link["parquet_field"]).split("/")[0].strip()
            fields.append(pf if pf.startswith(("csv.", "api.", "parquet.")) else f"parquet.{pf}")
        for p in link.get("api_paths") or []:
            p = str(p).split()[0]
            if p.startswith("data"):
                fields.append(f"api.{p}")
            elif p.startswith("api."):
                fields.append(p)
        namespaced = [f for f in fields if namespace_of(f) is not None]
        for i, a in enumerate(namespaced):
            for b in namespaced[i + 1 :]:
                assert_legal_verified_exact_link(a, b)
