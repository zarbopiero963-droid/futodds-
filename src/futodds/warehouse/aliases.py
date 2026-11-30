"""Non-destructive canonical team and league alias / entity-resolution engine.

RM-PR-13. This module never overwrites or deletes an observed raw string.
Every team label and every ``(country, competition)`` pair keeps its own
stable identifier; alias links are additive, reversible and auditable.

Confidence levels:

- ``CERTAIN`` — typographic / unicode / punctuation variants that share the
  same ASCII-alphanumeric normalized key (the 70 warehouse groups). The
  original strings are *linked*, never merged into a single surviving label.
- ``CANDIDATE`` — a plausible but unproven relationship. The only automatic
  candidate produced today is the country toponym pair
  ``Macedonia`` / ``North Macedonia`` on an otherwise identical competition
  name. Those leagues are **not** collapsed.
- ``UNRESOLVED`` — no alias claim (singletons, placeholders, TBC).

TBC and other placeholders are isolated: they are never placed in a
canonical group with a real team, even if a normalized key were to collide.

Homonymous competitions (for example "Premier League") are keyed strictly
on ``(country, competition)`` and are never collapsed across countries.

Identifier namespaces from ``futodds.identity`` / ``futodds.warehouse.identifiers``
are not used as join keys here: this engine resolves *names*, not Betfair
or internal match ids.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from futodds.warehouse.counts import (
    CERTAIN_TEAM_ALIAS_GROUPS,
    COMPETITION_NAMES,
    COUNTRIES,
    COUNTRY_COMPETITION_LEAGUES,
    PLACEHOLDER_TEAM_STRINGS,
    TBC_TEAM_STRINGS,
    TEAM_STRINGS,
    pl9_output_dir,
)


CONFIDENCE_CERTAIN = "CERTAIN"
CONFIDENCE_CANDIDATE = "CANDIDATE"
CONFIDENCE_UNRESOLVED = "UNRESOLVED"
CONFIDENCE_LEVELS = frozenset(
    {CONFIDENCE_CERTAIN, CONFIDENCE_CANDIDATE, CONFIDENCE_UNRESOLVED}
)

# Census constants verified on the PL-9 TEAM / LEAGUE registries (CSV scope).

# Exact, case-sensitive observed placeholders in the CSV TEAM_REGISTRY.
# Classification also accepts case-insensitive / patterned forms so synthetic
# tests and future raw strings are handled consistently.
EXACT_PLACEHOLDERS = frozenset(
    {
        "TBC",
        "TBA",
        "TBD",
        "Winner Semi-final 1",
        "Winner Semi-final 2",
        "Loser Semi-final 1",
        "Loser Semi-final 2",
    }
)
_TBC_EXACT = frozenset({"TBC", "tbc", "Tbc"})

_PLACEHOLDER_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"^(tbc|tba|tbd)$", re.IGNORECASE),
    re.compile(
        r"^(winner|loser)\s+semi[-\s]?final\s+\d+$",
        re.IGNORECASE,
    ),
    re.compile(
        r"^(winner|loser)\s+(of\s+)?(the\s+)?(semi[-\s]?finals?|quarter[-\s]?finals?|final|play[-\s]?offs?)\s*\d*$",
        re.IGNORECASE,
    ),
)

# Country toponym variants that may refer to the same state. Flagged
# CANDIDATE only — never used to merge league identities.
CANDIDATE_COUNTRY_VARIANT_GROUPS: tuple[frozenset[str], ...] = (
    frozenset({"Macedonia", "North Macedonia"}),
)

TEAM_STRING_ID_PREFIX = "TM_"
CANONICAL_GROUP_PREFIX = "CG_"
PLACEHOLDER_GROUP_PREFIX = "PH_"
LEAGUE_ID_PREFIX = "LG_"


class AliasError(ValueError):
    """Raised when an alias operation would be destructive or illegal."""


def _sha1_12(value: str) -> str:
    return hashlib.sha1(value.encode("utf-8")).hexdigest()[:12]


def team_string_id(raw_string: str) -> str:
    """Stable, content-addressed id of an exact raw team string.

    Matches the PL-9 TEAM_REGISTRY convention: ``TM_`` + first 12 hex
    characters of SHA-1(raw UTF-8). Different typography yields different
    ids; this is intentional and non-destructive.
    """
    if raw_string is None:
        raise AliasError("raw team string cannot be None")
    return TEAM_STRING_ID_PREFIX + _sha1_12(str(raw_string))


def normalize_team_key(raw_string: str) -> str:
    """ASCII-alphanumeric key used to detect typographic alias groups.

    Procedure (must stay stable): NFKD, drop combining marks, lower-case,
    replace every non-ASCII-alphanumeric character with a space, collapse
    whitespace. This is stricter than ``reconcile.entities.normalize_name``
    (which keeps non-ASCII letters such as ``ł``) and is the key that
    produces the 70 CERTAIN groups in the PL-9 TEAM_REGISTRY.
    """
    if raw_string is None:
        raise AliasError("raw team string cannot be None")
    decomposed = unicodedata.normalize("NFKD", str(raw_string))
    chars: list[str] = []
    for ch in decomposed:
        if unicodedata.combining(ch):
            continue
        if ch.isascii() and ch.isalnum():
            chars.append(ch.lower())
        else:
            chars.append(" ")
    return " ".join("".join(chars).split())


def classify_placeholder(raw_string: str) -> tuple[bool, bool]:
    """Return ``(is_placeholder, is_tbc)`` for a raw team string."""
    if raw_string is None:
        raise AliasError("raw team string cannot be None")
    text = str(raw_string).strip()
    if text in _TBC_EXACT or text.upper() == "TBC":
        return True, True
    if text in EXACT_PLACEHOLDERS:
        return True, False
    compact = " ".join(text.split())
    for pat in _PLACEHOLDER_PATTERNS:
        if pat.match(compact):
            is_tbc = compact.upper() == "TBC"
            return True, is_tbc
    return False, False


def _canonical_group_id(*, normalized_key: str, raw_string: str, isolated: bool) -> str:
    """Group id for a typographic cluster, or an isolated placeholder id.

    Isolated (placeholder / TBC) groups are keyed on the *exact* raw string
    so they can never share a group with a real team.
    """
    if isolated:
        return PLACEHOLDER_GROUP_PREFIX + _sha1_12(raw_string)
    return CANONICAL_GROUP_PREFIX + _sha1_12(normalized_key)


def league_key(country: str, competition: str) -> str:
    return f"{country}|{competition}"


def league_id(country: str, competition: str) -> str:
    return LEAGUE_ID_PREFIX + _sha1_12(league_key(country, competition))


def _country_variant_peers(country: str) -> frozenset[str]:
    for group in CANDIDATE_COUNTRY_VARIANT_GROUPS:
        if country in group:
            return group - {country}
    return frozenset()


@dataclass(frozen=True, slots=True)
class TeamAliasRecord:
    """One observed team string plus its non-destructive alias links."""

    raw_string: str
    team_string_id: str
    normalized_key: str
    canonical_group_id: str
    confidence: str
    is_placeholder: bool
    is_tbc: bool
    alias_partners: tuple[str, ...]
    note: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class LeagueAliasRecord:
    """One observed ``(country, competition)`` pair. Never cross-collapsed."""

    country: str
    competition: str
    league_key: str
    league_id: str
    confidence: str
    homonym_countries: tuple[str, ...]
    candidate_country_variants: tuple[str, ...]
    note: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class LeagueCandidateLink:
    """A CANDIDATE, non-merging link between two country-variant leagues."""

    left_country: str
    right_country: str
    competition: str
    left_league_key: str
    right_league_key: str
    confidence: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class TeamAliasTable:
    """Deterministic, reversible mapping of raw team strings."""

    records: tuple[TeamAliasRecord, ...]
    # raw_string -> record (complete, 1:1 with observed labels)
    by_raw: Mapping[str, TeamAliasRecord] = field(repr=False)
    # canonical_group_id -> raw strings (reversible)
    by_group: Mapping[str, tuple[str, ...]] = field(repr=False)

    def __iter__(self):
        return iter(self.records)

    def __len__(self) -> int:
        return len(self.records)

    def lookup(self, raw_string: str) -> TeamAliasRecord:
        try:
            return self.by_raw[raw_string]
        except KeyError as exc:
            raise AliasError(f"unknown team string: {raw_string!r}") from exc

    def canonicalize(self, raw_string: str) -> TeamAliasRecord:
        """Idempotent lookup: the record of the exact raw string, unchanged."""
        return self.lookup(raw_string)

    def originals_for_group(self, canonical_group_id: str) -> tuple[str, ...]:
        """Reverse map: every original string that belongs to a group."""
        try:
            return self.by_group[canonical_group_id]
        except KeyError as exc:
            raise AliasError(f"unknown canonical group: {canonical_group_id!r}") from exc


@dataclass(frozen=True)
class LeagueAliasTable:
    records: tuple[LeagueAliasRecord, ...]
    candidate_links: tuple[LeagueCandidateLink, ...]
    by_key: Mapping[str, LeagueAliasRecord] = field(repr=False)

    def __iter__(self):
        return iter(self.records)

    def __len__(self) -> int:
        return len(self.records)

    def lookup(self, country: str, competition: str) -> LeagueAliasRecord:
        key = league_key(country, competition)
        try:
            return self.by_key[key]
        except KeyError as exc:
            raise AliasError(
                f"unknown league pair: country={country!r} competition={competition!r}"
            ) from exc

    def canonicalize(self, country: str, competition: str) -> LeagueAliasRecord:
        return self.lookup(country, competition)


def resolve_teams(raw_strings: Iterable[str]) -> TeamAliasTable:
    """Build a non-destructive alias table from observed raw team strings.

    Input order does not affect identifiers. The output is sorted by
    ``raw_string`` for determinism. Duplicate inputs are collapsed to one
    record per distinct string (the string, not a guessed club identity,
    is the unit of identity).
    """
    unique: list[str] = []
    seen: set[str] = set()
    for raw in raw_strings:
        if raw is None:
            raise AliasError("raw team string cannot be None")
        text = str(raw)
        if text not in seen:
            seen.add(text)
            unique.append(text)

    prelim: list[tuple[str, str, str, bool, bool]] = []
    for text in unique:
        is_ph, is_tbc = classify_placeholder(text)
        key = normalize_team_key(text)
        prelim.append((text, team_string_id(text), key, is_ph, is_tbc))

    real_groups: dict[str, list[str]] = defaultdict(list)
    for text, _tid, key, is_ph, _is_tbc in prelim:
        if not is_ph:
            real_groups[key].append(text)

    records: list[TeamAliasRecord] = []
    for text, tid, key, is_ph, is_tbc in prelim:
        isolated = is_ph
        group_id = _canonical_group_id(
            normalized_key=key, raw_string=text, isolated=isolated
        )
        if isolated:
            partners: tuple[str, ...] = ()
            confidence = CONFIDENCE_UNRESOLVED
            if is_tbc:
                note = (
                    "Placeholder TBC is isolated and unresolved. It is never "
                    "merged with a real team string."
                )
            else:
                note = (
                    "Placeholder slot is isolated and unresolved. It is never "
                    "merged with a real team string."
                )
        else:
            members = tuple(sorted(real_groups[key]))
            partners = tuple(m for m in members if m != text)
            if partners:
                confidence = CONFIDENCE_CERTAIN
                note = (
                    "CERTAIN typographic / unicode / punctuation variant sharing "
                    "the same ASCII-alphanumeric normalized key. Original strings "
                    "are preserved and linked, not merged."
                )
            else:
                confidence = CONFIDENCE_UNRESOLVED
                note = (
                    "No other observed raw string shares this normalized key. "
                    "No alias is claimed."
                )
        records.append(
            TeamAliasRecord(
                raw_string=text,
                team_string_id=tid,
                normalized_key=key,
                canonical_group_id=group_id,
                confidence=confidence,
                is_placeholder=is_ph,
                is_tbc=is_tbc,
                alias_partners=partners,
                note=note,
            )
        )

    records_sorted = tuple(sorted(records, key=lambda r: r.raw_string))
    by_raw = {r.raw_string: r for r in records_sorted}
    groups: dict[str, list[str]] = defaultdict(list)
    for r in records_sorted:
        groups[r.canonical_group_id].append(r.raw_string)
    by_group = {gid: tuple(members) for gid, members in groups.items()}
    return TeamAliasTable(records=records_sorted, by_raw=by_raw, by_group=by_group)


def resolve_leagues(
    pairs: Iterable[tuple[str, str]],
) -> LeagueAliasTable:
    """Build a non-destructive league table keyed on ``(country, competition)``.

    Homonymous competition names in different countries receive distinct
    ``league_id`` values. ``Macedonia`` / ``North Macedonia`` pairs with the
    same competition name are linked as ``CANDIDATE`` only and are not merged.
    """
    unique: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for country, competition in pairs:
        if country is None or competition is None:
            raise AliasError("league country and competition cannot be None")
        item = (str(country), str(competition))
        if item not in seen:
            seen.add(item)
            unique.append(item)

    by_competition: dict[str, list[str]] = defaultdict(list)
    for country, competition in unique:
        if country not in by_competition[competition]:
            by_competition[competition].append(country)

    pair_set = set(unique)
    records: list[LeagueAliasRecord] = []
    links: list[LeagueCandidateLink] = []
    seen_links: set[tuple[str, str, str]] = set()

    for country, competition in unique:
        key = league_key(country, competition)
        lid = league_id(country, competition)
        homonyms = tuple(
            sorted(c for c in by_competition[competition] if c != country)
        )
        peers = _country_variant_peers(country)
        present_peers = tuple(
            sorted(p for p in peers if (p, competition) in pair_set)
        )
        if present_peers:
            confidence = CONFIDENCE_CANDIDATE
            note = (
                "CANDIDATE country-toponym variant "
                f"({country} / {', '.join(present_peers)}) on an identical "
                "competition name. The (country, competition) identities are "
                "NOT merged."
            )
            for peer in present_peers:
                left, right = sorted((country, peer))
                link_key = (left, right, competition)
                if link_key not in seen_links:
                    seen_links.add(link_key)
                    links.append(
                        LeagueCandidateLink(
                            left_country=left,
                            right_country=right,
                            competition=competition,
                            left_league_key=league_key(left, competition),
                            right_league_key=league_key(right, competition),
                            confidence=CONFIDENCE_CANDIDATE,
                            reason=(
                                "Country toponym variant "
                                f"{left!r} / {right!r}; leagues stay distinct."
                            ),
                        )
                    )
        else:
            confidence = CONFIDENCE_UNRESOLVED
            if homonyms:
                note = (
                    "Homonymous competition name also observed in: "
                    + ", ".join(homonyms)
                    + ". Distinct (country, competition) identities are preserved."
                )
            else:
                note = "Unique (country, competition) pair. No alias is claimed."
        records.append(
            LeagueAliasRecord(
                country=country,
                competition=competition,
                league_key=key,
                league_id=lid,
                confidence=confidence,
                homonym_countries=homonyms,
                candidate_country_variants=present_peers,
                note=note,
            )
        )

    records_sorted = tuple(
        sorted(records, key=lambda r: (r.country, r.competition))
    )
    links_sorted = tuple(
        sorted(links, key=lambda x: (x.left_country, x.right_country, x.competition))
    )
    by_key = {r.league_key: r for r in records_sorted}
    return LeagueAliasTable(
        records=records_sorted, candidate_links=links_sorted, by_key=by_key
    )


def export_alias_audit(
    teams: TeamAliasTable,
    leagues: LeagueAliasTable | None = None,
) -> dict[str, Any]:
    """Deterministic alias-mapping statistics and collision audit.

    The audit is a pure function of the two tables: no clock, no RNG, no
    input-order dependence. ``destructive_merges`` and
    ``cross_country_league_collapses`` must be zero for a legal table.
    """
    certain_groups = {
        r.canonical_group_id
        for r in teams
        if r.confidence == CONFIDENCE_CERTAIN and not r.is_placeholder
    }
    strings_in_certain = [
        r.raw_string for r in teams if r.canonical_group_id in certain_groups
    ]
    placeholders = [r.raw_string for r in teams if r.is_placeholder]
    tbc = [r.raw_string for r in teams if r.is_tbc]

    # Collision / safety checks (must be zero).
    tbc_merged = 0
    for r in teams:
        if not r.is_placeholder:
            continue
        partners = teams.by_group[r.canonical_group_id]
        if any(not teams.by_raw[p].is_placeholder for p in partners):
            tbc_merged += 1

    # A destructive merge would be two different raw strings sharing one
    # team_string_id, or a placeholder sitting in a real CERTAIN group.
    id_to_raws: dict[str, list[str]] = defaultdict(list)
    for r in teams:
        id_to_raws[r.team_string_id].append(r.raw_string)
    destructive = sum(1 for raws in id_to_raws.values() if len(raws) > 1)

    audit: dict[str, Any] = {
        "schema_version": 1,
        "n_team_strings": len(teams),
        "n_certain_alias_groups": len(certain_groups),
        "n_strings_in_certain_groups": len(strings_in_certain),
        "n_placeholder": len(placeholders),
        "n_tbc": len(tbc),
        "placeholder_strings": sorted(placeholders),
        "tbc_strings": sorted(tbc),
        "certain_group_ids": sorted(certain_groups),
        "destructive_merges": destructive,
        "tbc_or_placeholder_merged_with_real_teams": tbc_merged,
        "census_expected": {
            "team_strings": TEAM_STRINGS,
            "certain_alias_groups": CERTAIN_TEAM_ALIAS_GROUPS,
            "placeholder_team_strings": PLACEHOLDER_TEAM_STRINGS,
            "tbc_team_strings": TBC_TEAM_STRINGS,
        },
    }

    if leagues is not None:
        competitions = {r.competition for r in leagues}
        countries = {r.country for r in leagues}
        homonym_names = sorted(
            {r.competition for r in leagues if r.homonym_countries}
        )
        # Collapse would mean two countries sharing one league_id.
        id_to_keys: dict[str, list[str]] = defaultdict(list)
        for r in leagues:
            id_to_keys[r.league_id].append(r.league_key)
        collapses = sum(1 for keys in id_to_keys.values() if len(keys) > 1)
        audit.update(
            {
                "n_leagues": len(leagues),
                "n_competition_names": len(competitions),
                "n_countries": len(countries),
                "n_homonymous_competition_names": len(homonym_names),
                "n_candidate_country_links": len(leagues.candidate_links),
                "candidate_country_links": [
                    link.to_dict() for link in leagues.candidate_links
                ],
                "cross_country_league_collapses": collapses,
                "league_census_expected": {
                    "country_competition_leagues": COUNTRY_COMPETITION_LEAGUES,
                    "competition_names": COMPETITION_NAMES,
                    "countries": COUNTRIES,
                },
            }
        )
    return audit


def assert_non_destructive(teams: TeamAliasTable, leagues: LeagueAliasTable | None = None) -> None:
    """Raise ``AliasError`` if any safety invariant is violated."""
    audit = export_alias_audit(teams, leagues)
    if audit["destructive_merges"] != 0:
        raise AliasError(
            f"destructive team_string_id collision: {audit['destructive_merges']}"
        )
    if audit["tbc_or_placeholder_merged_with_real_teams"] != 0:
        raise AliasError("placeholder / TBC merged with a real team")
    if leagues is not None and audit["cross_country_league_collapses"] != 0:
        raise AliasError("cross-country league identities were collapsed")
    # Every record's team_string_id must equal the hash of its raw string.
    for r in teams:
        expected = team_string_id(r.raw_string)
        if r.team_string_id != expected:
            raise AliasError(
                f"team_string_id mutated for {r.raw_string!r}: "
                f"{r.team_string_id} != {expected}"
            )
        if r.confidence not in CONFIDENCE_LEVELS:
            raise AliasError(f"illegal confidence {r.confidence!r}")
        if r.is_tbc and not r.is_placeholder:
            raise AliasError("is_tbc requires is_placeholder")
        if r.is_placeholder and r.confidence != CONFIDENCE_UNRESOLVED:
            raise AliasError("placeholders must remain UNRESOLVED")
        if r.is_placeholder and r.alias_partners:
            raise AliasError("placeholders cannot have alias partners")


def load_team_strings_from_warehouse(output_dir: Path | None = None) -> list[str]:
    """Read ``team_name_raw`` from the PL-9 TEAM_REGISTRY (originals untouched)."""
    import pyarrow.parquet as pq

    root = Path(output_dir) if output_dir is not None else pl9_output_dir()
    if root is None:
        raise FileNotFoundError("PL-9 warehouse output is not available")
    path = root / "dw" / "TEAM_REGISTRY" / "team_registry.parquet"
    table = pq.read_table(path, columns=["team_name_raw"])
    return [str(v) for v in table.column("team_name_raw").to_pylist()]


def load_league_pairs_from_warehouse(output_dir: Path | None = None) -> list[tuple[str, str]]:
    """Read ``(country, competition_name)`` from the PL-9 LEAGUE_REGISTRY."""
    import pyarrow.parquet as pq

    root = Path(output_dir) if output_dir is not None else pl9_output_dir()
    if root is None:
        raise FileNotFoundError("PL-9 warehouse output is not available")
    path = root / "dw" / "LEAGUE_REGISTRY" / "league_registry.parquet"
    table = pq.read_table(path, columns=["country", "competition_name"])
    countries = table.column("country").to_pylist()
    comps = table.column("competition_name").to_pylist()
    return [(str(c), str(n)) for c, n in zip(countries, comps)]



def canonical_team_id(raw_string: str, table: TeamAliasTable | None = None) -> str:
    """Canonical team id for downstream aggregation.

    Typographic CERTAIN variants (for example ``Al Ittihad`` / ``Al-Ittihad``)
    share a ``canonical_group_id``. Placeholders and TBC stay on their
    isolated ``PH_`` id and are never merged with a real team.

    This is *not* a claim that two clubs sharing one raw string in
    different countries are the same club: the unit of identity is the
    observed string (plus typographic links), not a guessed organisation.
    Downstream profiles must still key leagues on ``canonical_league_id``.
    """
    if raw_string is None:
        raise AliasError("raw team string cannot be None")
    if table is not None:
        return table.lookup(raw_string).canonical_group_id
    is_ph, _is_tbc = classify_placeholder(raw_string)
    key = normalize_team_key(raw_string)
    return _canonical_group_id(normalized_key=key, raw_string=str(raw_string), isolated=is_ph)


def canonical_league_id(country: str, competition: str) -> str:
    """Canonical league id keyed strictly on ``(country, competition)``.

    Never hash or group on the raw competition name alone: "Premier League"
    in England and "Premier League" in Egypt are distinct identities.
    ``Macedonia`` / ``North Macedonia`` pairs stay distinct ids (CANDIDATE
    link only; see :func:`resolve_leagues`).
    """
    if country is None or competition is None:
        raise AliasError("canonical_league_id requires both country and competition")
    if str(country).strip() == "" or str(competition).strip() == "":
        raise AliasError("canonical_league_id requires non-empty country and competition")
    return league_id(str(country), str(competition))


def attach_canonical_ids(
    frame: "Any",
    *,
    teams: TeamAliasTable | None = None,
    home_col: str = "home",
    away_col: str = "away",
    country_col: str = "country",
    competition_col: str = "competition",
) -> "Any":
    """Return a copy with canonical team / league ids. Original columns kept.

    Added columns (when the source columns exist):

    - ``home_team_string_id`` / ``away_team_string_id`` — exact-string ids
    - ``home_canonical_team_id`` / ``away_canonical_team_id`` — typographic groups
    - ``league_id`` — ``canonical_league_id(country, competition)``
    - ``league_key`` — ``country|competition`` if not already present
    """
    import pandas as pd

    if frame is None:
        raise AliasError("frame cannot be None")
    out = frame.copy()

    def _map_unique(series, fn):
        values = series.astype(str)
        uniq = pd.unique(values.to_numpy())
        mapping = {v: fn(v) for v in uniq}
        return values.map(mapping)

    if home_col in out.columns:
        homes = out[home_col]
        out["home_team_string_id"] = _map_unique(homes, team_string_id)
        out["home_canonical_team_id"] = _map_unique(
            homes, lambda v: canonical_team_id(v, teams)
        )
    if away_col in out.columns:
        aways = out[away_col]
        out["away_team_string_id"] = _map_unique(aways, team_string_id)
        out["away_canonical_team_id"] = _map_unique(
            aways, lambda v: canonical_team_id(v, teams)
        )
    if country_col in out.columns and competition_col in out.columns:
        pairs = pd.DataFrame(
            {
                "country": out[country_col].astype(str),
                "competition": out[competition_col].astype(str),
            }
        )
        uniq = pairs.drop_duplicates()
        id_map = {
            (r.country, r.competition): canonical_league_id(r.country, r.competition)
            for r in uniq.itertuples(index=False)
        }
        key_map = {
            (r.country, r.competition): league_key(r.country, r.competition)
            for r in uniq.itertuples(index=False)
        }
        idx = list(zip(pairs["country"], pairs["competition"]))
        out["league_id"] = [id_map[k] for k in idx]
        if "league_key" not in out.columns:
            out["league_key"] = [key_map[k] for k in idx]
    return out


def resolve_from_warehouse(
    output_dir: Path | None = None,
) -> tuple[TeamAliasTable, LeagueAliasTable, dict[str, Any]]:
    """Run the engine on the real PL-9 registries and return the audit."""
    teams = resolve_teams(load_team_strings_from_warehouse(output_dir))
    leagues = resolve_leagues(load_league_pairs_from_warehouse(output_dir))
    assert_non_destructive(teams, leagues)
    return teams, leagues, export_alias_audit(teams, leagues)


__all__ = [
    "CANDIDATE_COUNTRY_VARIANT_GROUPS",
    "CERTAIN_TEAM_ALIAS_GROUPS",
    "CONFIDENCE_CANDIDATE",
    "CONFIDENCE_CERTAIN",
    "CONFIDENCE_LEVELS",
    "CONFIDENCE_UNRESOLVED",
    "EXACT_PLACEHOLDERS",
    "PLACEHOLDER_TEAM_STRINGS",
    "TBC_TEAM_STRINGS",
    "AliasError",
    "LeagueAliasRecord",
    "LeagueAliasTable",
    "LeagueCandidateLink",
    "TeamAliasRecord",
    "TeamAliasTable",
    "assert_non_destructive",
    "attach_canonical_ids",
    "canonical_league_id",
    "canonical_team_id",
    "classify_placeholder",
    "export_alias_audit",
    "league_id",
    "league_key",
    "load_league_pairs_from_warehouse",
    "load_team_strings_from_warehouse",
    "normalize_team_key",
    "resolve_from_warehouse",
    "resolve_leagues",
    "resolve_teams",
    "team_string_id",
]
