"""Cross-source field equivalence discipline.

Equivalence is never assumed. The only legal classes are:

- VERIFIED_EXACT
- VERIFIED_PARTIAL
- CANDIDATE_UNVERIFIED
- SOURCE_SPECIFIC

Name-only or documentation-only correspondences must stay
CANDIDATE_UNVERIFIED. They must never be upgraded to VERIFIED_EXACT.
"""
from __future__ import annotations

from typing import Any, Mapping

EQUIVALENCE_CLASSES = frozenset(
    {
        "VERIFIED_EXACT",
        "VERIFIED_PARTIAL",
        "CANDIDATE_UNVERIFIED",
        "SOURCE_SPECIFIC",
    }
)

VERIFIED_CLASSES = frozenset({"VERIFIED_EXACT", "VERIFIED_PARTIAL"})


def assert_legal_class(value: str) -> str:
    if value not in EQUIVALENCE_CLASSES:
        raise ValueError(f"illegal equivalence class: {value!r}")
    return value


def classify_correspondence(
    *,
    csv_correspondence: str | None = None,
    parquet_correspondence: str | None = None,
    path: str = "",
    explicitly_verified: str | None = None,
) -> tuple[str, str]:
    """Return (class, note) without inventing equivalences.

    ``explicitly_verified`` may be VERIFIED_EXACT or VERIFIED_PARTIAL only when
    a documented archive comparison already supports that path. Anything else
    that merely names a counterpart stays CANDIDATE_UNVERIFIED.
    """
    if explicitly_verified in VERIFIED_CLASSES:
        return explicitly_verified, "Recorded from a documented archive comparison."

    text = " ".join(
        str(x).lower()
        for x in (csv_correspondence, parquet_correspondence)
        if x
    )
    if "name only" in text or "not cross-checked" in text:
        return "CANDIDATE_UNVERIFIED", "Name-only correspondence; not value-verified."
    if path.endswith((".opening", ".closing", ".peak")):
        return "CANDIDATE_UNVERIFIED", (
            "Opening/closing/peak subfields are not assumed equal to a single CSV odds cell."
        )
    if csv_correspondence or parquet_correspondence:
        return "CANDIDATE_UNVERIFIED", "Recorded correspondence without a value demonstration."
    return "SOURCE_SPECIFIC", "No correspondence recorded."


def cannot_upgrade_name_only(current: str, proposed: str) -> bool:
    """Return True if the proposed upgrade would violate the discipline."""
    assert_legal_class(current)
    assert_legal_class(proposed)
    if current in {"CANDIDATE_UNVERIFIED", "SOURCE_SPECIFIC"} and proposed in VERIFIED_CLASSES:
        return True
    if current == "VERIFIED_PARTIAL" and proposed == "VERIFIED_EXACT":
        return True
    return False


def refuse_illegal_upgrade(current: str, proposed: str) -> str:
    if cannot_upgrade_name_only(current, proposed):
        raise ValueError(
            f"illegal equivalence upgrade {current} -> {proposed}: "
            "name-only or partial links cannot be promoted without new evidence"
        )
    return assert_legal_class(proposed)


def dictionary_source_ok(source: str) -> bool:
    """PL-9 observed sources, including nested parquet and API Free observations.

    The warehouse FIELD_DICTIONARY contract still uses the four canonical
    families (CSV, PARQUET, API_PREMIUM, TOKEN). Observed rows may use
    more specific source labels that map into those families.
    """
    families = {
        "CSV",
        "PARQUET",
        "PARQUET_NESTED_JSON",
        "API_FREE_OBSERVED",
        "API_PREMIUM",
        "TOKEN",
        "TOKEN_DOCUMENTED",
    }
    return source in families


def family_of(source: str) -> str:
    return {
        "CSV": "CSV",
        "PARQUET": "PARQUET",
        "PARQUET_NESTED_JSON": "PARQUET",
        "API_FREE_OBSERVED": "API_PREMIUM",
        "API_PREMIUM": "API_PREMIUM",
        "TOKEN": "TOKEN",
        "TOKEN_DOCUMENTED": "TOKEN",
    }.get(source, "UNKNOWN")
