"""Entity reconciliation helpers (names / identifiers across sources).

Equivalences are never assumed: a match is proposed, not proven, until a
later audit records demonstrated evidence.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Iterable


_WS = re.compile(r"\s+")
_PUNCT = re.compile(r"[^\w\s]", re.UNICODE)


def normalize_name(value: str) -> str:
    """Lower-case, strip accents and punctuation, collapse whitespace."""
    if value is None:
        raise ValueError("name cannot be None")
    decomposed = unicodedata.normalize("NFKD", str(value))
    ascii_like = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    cleaned = _PUNCT.sub(" ", ascii_like.lower())
    return _WS.sub(" ", cleaned).strip()


@dataclass(frozen=True)
class EntityCandidate:
    left_id: str
    right_id: str
    left_name: str
    right_name: str
    method: str
    confidence: float
    demonstrated: bool = False
    evidence: str = ""


def propose_name_matches(
    left: Iterable[tuple[str, str]],
    right: Iterable[tuple[str, str]],
) -> list[EntityCandidate]:
    """Propose 1:1 name matches where normalised names collide uniquely.

    ``demonstrated`` is always False: name equality is not a proven join.
    """
    left_map: dict[str, list[tuple[str, str]]] = {}
    right_map: dict[str, list[tuple[str, str]]] = {}
    for eid, name in left:
        left_map.setdefault(normalize_name(name), []).append((eid, name))
    for eid, name in right:
        right_map.setdefault(normalize_name(name), []).append((eid, name))

    out: list[EntityCandidate] = []
    for key, lvals in left_map.items():
        rvals = right_map.get(key, [])
        if len(lvals) == 1 and len(rvals) == 1:
            (lid, lname), (rid, rname) = lvals[0], rvals[0]
            out.append(
                EntityCandidate(
                    left_id=lid,
                    right_id=rid,
                    left_name=lname,
                    right_name=rname,
                    method="unique_normalized_name",
                    confidence=1.0,
                    demonstrated=False,
                    evidence="Proposed only; not a demonstrated cross-source equivalence.",
                )
            )
    return out
