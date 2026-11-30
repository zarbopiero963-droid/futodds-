"""Canonical ``league_id`` and ``team_id`` (GATE 3).

V1 keyed league state with raw ``row["competition"]``. There are 1,591
competition names but 1,903 distinct ``(country, competition)`` pairs, so
homonymous competitions (e.g. "Premier League" in different countries)
were aggregated. V2 keys:

- ``league_id``: stable hash of the exact pair ``(country, competition)``.
- ``team_id``: stable hash of ``(country, normalized team name)`` for
  ordinary clubs (conservative: the same surface name in two countries
  is never merged).
- Placeholder / TBC teams receive a *unique per-appearance* id and are
  never aggregated with each other.

Identifier namespaces (PL-9 / PL-11 correction) remain distinct:
``csv.id_betfair`` is never equal to ``parquet.event_id`` / ``api.fixture_id``.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from typing import Any, Mapping

from futodds.identity.namespaces import (
    IdentityError,
    IdNamespace,
    TypedId,
    forbid_cross_namespace_join,
    parse_typed_id,
)


PLACEHOLDER_NAMES = frozenset(
    {
        "tbc",
        "tba",
        "tbd",
        "to be confirmed",
        "to be announced",
        "winner",
        "loser",
        "home",
        "away",
        "qualifier",
        "n/a",
        "na",
        "unknown",
    }
)
_PLACEHOLDER_PREFIXES = (
    "winner of",
    "loser of",
    "winner:",
    "loser:",
    "tbc ",
    "tba ",
)


def normalize_entity_name(value: Any) -> str:
    """Unicode-normalise, casefold, strip punctuation noise, collapse spaces."""
    if value is None:
        return ""
    text = unicodedata.normalize("NFKC", str(value)).casefold().strip()
    text = re.sub(r"[^\w\s]+", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def is_placeholder_team(name: Any, is_tbc: bool = False) -> bool:
    if is_tbc:
        return True
    norm = normalize_entity_name(name)
    if not norm:
        return True
    if norm in PLACEHOLDER_NAMES:
        return True
    return any(norm.startswith(prefix) for prefix in _PLACEHOLDER_PREFIXES)


def _digest(*parts: str, prefix: str) -> str:
    payload = "\0".join(parts).encode("utf-8")
    return f"{prefix}{hashlib.sha256(payload).hexdigest()[:16]}"


def make_league_id(country: Any, competition: Any) -> str:
    """Canonical league key: strictly ``(country, competition)`` raw strings.

    Raw (not normalised) strings are used so that two competitions that
    differ only by punctuation remain distinct rather than being silently
    merged. The pair is the identity; the name alone is never sufficient.
    """
    country_s = "" if country is None else str(country).strip()
    competition_s = "" if competition is None else str(competition).strip()
    if not country_s or not competition_s:
        # Still distinct, but flagged by the empty component.
        country_s = country_s or "__MISSING_COUNTRY__"
        competition_s = competition_s or "__MISSING_COMPETITION__"
    return _digest(country_s, competition_s, prefix="LG_")


def make_team_id(
    country: Any,
    team_name: Any,
    *,
    is_tbc: bool = False,
    appearance_key: str | None = None,
) -> str:
    """Canonical team key.

    Ordinary clubs: ``(country, normalised name)``.
    Placeholders / TBC: unique ``(country, raw name, appearance_key)``.
    An appearance_key is mandatory for placeholders so two ``TBC`` sides
    are never aggregated.
    """
    country_s = "" if country is None else str(country).strip()
    if is_placeholder_team(team_name, is_tbc=is_tbc):
        if not appearance_key:
            raise IdentityError(
                "placeholder/TBC teams require a unique appearance_key; "
                "they must never share a team_id"
            )
        raw = "" if team_name is None else str(team_name)
        return _digest(country_s, raw, str(appearance_key), prefix="TM_PH_")
    return _digest(country_s, normalize_entity_name(team_name), prefix="TM_")


def appearance_key_for_side(row: Mapping[str, Any], side: str) -> str:
    """Stable unique key for a placeholder appearance (one side of one match)."""
    kickoff = str(row.get("kickoff") or row.get("kickoff_utc") or "")
    home = str(row.get("home") or "")
    away = str(row.get("away") or "")
    league = str(row.get("league_id") or row.get("competition") or "")
    src = str(row.get("source_member") or "")
    rnum = str(row.get("source_row_num") or "")
    return f"{kickoff}|{home}|{away}|{league}|{side}|{src}|{rnum}"


def attach_canonical_ids(row: Mapping[str, Any]) -> dict[str, Any]:
    """Return a shallow copy with league_id, team_id_home, team_id_away."""
    out = dict(row)
    country = out.get("country")
    out["league_id"] = make_league_id(country, out.get("competition"))
    is_tbc = bool(out.get("is_tbc", False))
    out["team_id_home"] = make_team_id(
        country,
        out.get("home"),
        is_tbc=is_tbc or is_placeholder_team(out.get("home")),
        appearance_key=appearance_key_for_side(out, "home"),
    )
    out["team_id_away"] = make_team_id(
        country,
        out.get("away"),
        is_tbc=is_tbc or is_placeholder_team(out.get("away")),
        appearance_key=appearance_key_for_side(out, "away"),
    )
    return out


# Re-export namespace guards so tests can pin the Betfair / fixture rule
# next to canonical entity tests.
__all__ = [
    "IdentityError",
    "IdNamespace",
    "PLACEHOLDER_NAMES",
    "TypedId",
    "appearance_key_for_side",
    "attach_canonical_ids",
    "forbid_cross_namespace_join",
    "is_placeholder_team",
    "make_league_id",
    "make_team_id",
    "normalize_entity_name",
    "parse_typed_id",
]
