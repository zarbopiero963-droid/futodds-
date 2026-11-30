"""Typed identifier wrappers on top of the PL-9 warehouse namespaces.

Correction PL9-IDNS-001 (integrated, not duplicated):

- ``csv.id_betfair`` / ``api.id_betfair`` belong to ``betfair_event_id``.
- ``parquet.event_id`` / ``api.fixture_id`` belong to the *same* canonical
  namespace ``internal_futodds_match_id``. The Parquet column name is a
  legacy label; its values are the internal Futodds match id.
- The CSV derived key ``kickoff|home|away`` is a third namespace
  (``csv_match_key``).

Canonical namespaces must never be joined or equated with each other,
even when a numeric string happens to coincide. Archive evidence
(2025-09-26, Atletico GO vs America MG): parquet.event_id = api.fixture_id
= 9568409; csv.id_betfair = 34759166.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable

from futodds.warehouse.identifiers import (
    ARCHIVE_ATLETICO_GO_FIXTURE_ID,
    ARCHIVE_ATLETICO_GO_ID_BETFAIR,
    BETFAIR_EVENT_ID,
    INTERNAL_FUTODDS_MATCH_ID,
    OVERLOADED_UNASSIGNED,
    assert_dictionary_links_respect_namespaces,
    assert_legal_verified_exact_link,
    known_illegal_links,
    namespace_of,
    reject_cross_namespace_id_collision,
    same_namespace,
)

CSV_MATCH_KEY_NAMESPACE = "csv_match_key"


class IdentityError(ValueError):
    """Raised when two identifiers from distinct canonical namespaces are equated or joined."""


class IdNamespace(str, Enum):
    """Field-level labels. Equality and joins use :func:`canonical_namespace`."""

    CSV_ID_BETFAIR = "csv.id_betfair"
    PARQUET_EVENT_ID = "parquet.event_id"
    API_FIXTURE_ID = "api.fixture_id"
    CSV_MATCH_KEY = "csv.kickoff_home_away"


ID_NAMESPACE_CSV_ID_BETFAIR = IdNamespace.CSV_ID_BETFAIR
ID_NAMESPACE_PARQUET_EVENT_ID = IdNamespace.PARQUET_EVENT_ID
ID_NAMESPACE_API_FIXTURE_ID = IdNamespace.API_FIXTURE_ID
ID_NAMESPACE_CSV_MATCH_KEY = IdNamespace.CSV_MATCH_KEY

_CANONICAL: dict[IdNamespace, str] = {
    IdNamespace.CSV_ID_BETFAIR: BETFAIR_EVENT_ID,
    IdNamespace.PARQUET_EVENT_ID: INTERNAL_FUTODDS_MATCH_ID,
    IdNamespace.API_FIXTURE_ID: INTERNAL_FUTODDS_MATCH_ID,
    IdNamespace.CSV_MATCH_KEY: CSV_MATCH_KEY_NAMESPACE,
}


def canonical_namespace(namespace: IdNamespace | str) -> str:
    """Return the PL-9 canonical namespace for a field label."""
    ns = namespace if isinstance(namespace, IdNamespace) else IdNamespace(namespace)
    return _CANONICAL[ns]


# Pairs of field labels whose *canonical* namespaces differ. Joining
# parquet.event_id with api.fixture_id is legal (same canonical namespace).
FORBIDDEN_CROSS_NAMESPACE_JOINS: tuple[tuple[IdNamespace, IdNamespace], ...] = tuple(
    (left, right)
    for left in IdNamespace
    for right in IdNamespace
    if canonical_namespace(left) != canonical_namespace(right)
    # Keep a stable, undirected listing (enum order).
    and left.value < right.value
)


@dataclass(frozen=True, slots=True)
class TypedId:
    """An identifier that carries its field label and canonical namespace.

    Equality is canonical-namespace-sensitive: ``parquet.event_id=9568409``
    equals ``api.fixture_id=9568409``, but neither equals
    ``csv.id_betfair=9568409``.
    """

    namespace: IdNamespace
    value: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", str(self.value).strip())
        if self.value == "":
            raise IdentityError("identifier value cannot be empty")

    @property
    def canonical(self) -> str:
        return canonical_namespace(self.namespace)

    def __eq__(self, other: object) -> bool:  # type: ignore[override]
        if not isinstance(other, TypedId):
            return NotImplemented
        return self.canonical == other.canonical and self.value == other.value

    def __hash__(self) -> int:
        return hash((self.canonical, self.value))


def parse_typed_id(namespace: IdNamespace | str, value: object) -> TypedId:
    if isinstance(namespace, str):
        namespace = IdNamespace(namespace)
    if value is None:
        raise IdentityError("identifier value cannot be None")
    return TypedId(namespace=namespace, value=str(value))


def assert_same_namespace(left: TypedId, right: TypedId) -> None:
    """Refuse comparison across distinct *canonical* namespaces."""
    if left.canonical != right.canonical:
        raise IdentityError(
            f"refusing to equate or join {left.namespace.value}={left.value!r} "
            f"({left.canonical}) with {right.namespace.value}={right.value!r} "
            f"({right.canonical}). Distinct namespaces are never interchangeable; "
            "csv.id_betfair is not parquet.event_id and is not api.fixture_id."
        )


def forbid_cross_namespace_join(
    left_namespace: IdNamespace | str,
    right_namespace: IdNamespace | str,
) -> None:
    """Guard for frame joins: only identical canonical namespaces may be joined on ID."""
    left = left_namespace if isinstance(left_namespace, IdNamespace) else IdNamespace(left_namespace)
    right = right_namespace if isinstance(right_namespace, IdNamespace) else IdNamespace(right_namespace)
    if canonical_namespace(left) != canonical_namespace(right):
        raise IdentityError(
            f"forbidden cross-namespace join: {left.value} = {right.value}. "
            "id_betfair is not event_id and is not fixture_id. "
            "parquet.event_id and api.fixture_id share internal_futodds_match_id."
        )


def assert_all_same_namespace(ids: Iterable[TypedId]) -> str | None:
    seen: str | None = None
    for item in ids:
        if seen is None:
            seen = item.canonical
        elif item.canonical != seen:
            raise IdentityError(
                f"mixed identifier namespaces in one collection: {seen} vs {item.canonical}"
            )
    return seen


__all__ = [
    "ARCHIVE_ATLETICO_GO_FIXTURE_ID",
    "ARCHIVE_ATLETICO_GO_ID_BETFAIR",
    "BETFAIR_EVENT_ID",
    "CSV_MATCH_KEY_NAMESPACE",
    "FORBIDDEN_CROSS_NAMESPACE_JOINS",
    "ID_NAMESPACE_API_FIXTURE_ID",
    "ID_NAMESPACE_CSV_ID_BETFAIR",
    "ID_NAMESPACE_CSV_MATCH_KEY",
    "ID_NAMESPACE_PARQUET_EVENT_ID",
    "INTERNAL_FUTODDS_MATCH_ID",
    "OVERLOADED_UNASSIGNED",
    "IdNamespace",
    "IdentityError",
    "TypedId",
    "assert_all_same_namespace",
    "assert_dictionary_links_respect_namespaces",
    "assert_legal_verified_exact_link",
    "assert_same_namespace",
    "canonical_namespace",
    "forbid_cross_namespace_join",
    "known_illegal_links",
    "namespace_of",
    "parse_typed_id",
    "reject_cross_namespace_id_collision",
    "same_namespace",
]
