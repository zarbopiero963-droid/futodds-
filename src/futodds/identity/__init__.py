"""Strict identifier namespaces for FUTODDS sources.

This package is a typed-ID facade over ``futodds.warehouse.identifiers``
(PL-9, correction PL9-IDNS-001). It does not define a second, conflicting
namespace model.

Canonical namespaces:

- ``betfair_event_id``: CSV / API ``id_betfair`` (e.g. 34759166)
- ``internal_futodds_match_id``: Parquet ``event_id`` *and* API ``fixture_id``
  (e.g. both 9568409 on the 2025-09-26 archive match)
- ``csv_match_key``: derived ``kickoff|home|away``

``id_betfair`` is never interchangeable with ``event_id`` or ``fixture_id``.
"""

from futodds.identity.namespaces import (
    ARCHIVE_ATLETICO_GO_FIXTURE_ID,
    ARCHIVE_ATLETICO_GO_ID_BETFAIR,
    BETFAIR_EVENT_ID,
    FORBIDDEN_CROSS_NAMESPACE_JOINS,
    ID_NAMESPACE_API_FIXTURE_ID,
    ID_NAMESPACE_CSV_ID_BETFAIR,
    ID_NAMESPACE_CSV_MATCH_KEY,
    ID_NAMESPACE_PARQUET_EVENT_ID,
    INTERNAL_FUTODDS_MATCH_ID,
    IdNamespace,
    IdentityError,
    TypedId,
    assert_same_namespace,
    canonical_namespace,
    forbid_cross_namespace_join,
    parse_typed_id,
    reject_cross_namespace_id_collision,
)

__all__ = [
    "ARCHIVE_ATLETICO_GO_FIXTURE_ID",
    "ARCHIVE_ATLETICO_GO_ID_BETFAIR",
    "BETFAIR_EVENT_ID",
    "FORBIDDEN_CROSS_NAMESPACE_JOINS",
    "ID_NAMESPACE_API_FIXTURE_ID",
    "ID_NAMESPACE_CSV_ID_BETFAIR",
    "ID_NAMESPACE_CSV_MATCH_KEY",
    "ID_NAMESPACE_PARQUET_EVENT_ID",
    "INTERNAL_FUTODDS_MATCH_ID",
    "IdNamespace",
    "IdentityError",
    "TypedId",
    "assert_same_namespace",
    "canonical_namespace",
    "forbid_cross_namespace_join",
    "parse_typed_id",
    "reject_cross_namespace_id_collision",
]
