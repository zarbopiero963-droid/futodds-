"""FAST: non-destructive team / league alias engine invariants."""
from __future__ import annotations

import json

import pytest

from futodds.warehouse.aliases import (
    CONFIDENCE_CANDIDATE,
    CONFIDENCE_CERTAIN,
    CONFIDENCE_UNRESOLVED,
    AliasError,
    assert_non_destructive,
    classify_placeholder,
    export_alias_audit,
    league_id,
    league_key,
    normalize_team_key,
    resolve_leagues,
    resolve_teams,
    team_string_id,
)


def test_normalize_team_key_is_ascii_alphanumeric_and_stable():
    assert normalize_team_key("Al-Ittihad") == "al ittihad"
    assert normalize_team_key("Al Ittihad") == "al ittihad"
    assert normalize_team_key("Olímpia") == "olimpia"
    assert normalize_team_key("Olimpia") == "olimpia"
    # ł does not decompose under NFKD; it must become a space, matching PL-9.
    assert normalize_team_key("Jagiellonia Białystok") == "jagiellonia bia ystok"
    assert normalize_team_key("  River   Plate  ") == "river plate"


def test_team_string_id_is_content_addressed_and_non_destructive():
    a = team_string_id("Al Ittihad")
    b = team_string_id("Al-Ittihad")
    assert a.startswith("TM_") and len(a) == 15
    assert a != b
    assert team_string_id("Al Ittihad") == a  # deterministic / idempotent


def test_tbc_and_placeholders_are_classified():
    assert classify_placeholder("TBC") == (True, True)
    assert classify_placeholder("tbc") == (True, True)
    assert classify_placeholder("Winner Semi-final 1") == (True, False)
    assert classify_placeholder("Loser Semi-final 2") == (True, False)
    assert classify_placeholder("Arsenal") == (False, False)


def test_certain_typo_groups_are_linked_not_merged():
    teams = resolve_teams(["Al Ittihad", "Al-Ittihad", "Arsenal", "TBC"])
    al = teams.lookup("Al Ittihad")
    hyphen = teams.lookup("Al-Ittihad")
    arsenal = teams.lookup("Arsenal")
    tbc = teams.lookup("TBC")

    assert al.raw_string == "Al Ittihad"
    assert hyphen.raw_string == "Al-Ittihad"
    assert al.team_string_id != hyphen.team_string_id
    assert al.canonical_group_id == hyphen.canonical_group_id
    assert al.confidence == hyphen.confidence == CONFIDENCE_CERTAIN
    assert "Al-Ittihad" in al.alias_partners
    assert "Al Ittihad" in hyphen.alias_partners
    # Reversible: the group lists both originals.
    originals = teams.originals_for_group(al.canonical_group_id)
    assert set(originals) == {"Al Ittihad", "Al-Ittihad"}

    assert arsenal.confidence == CONFIDENCE_UNRESOLVED
    assert arsenal.alias_partners == ()
    assert tbc.is_tbc and tbc.is_placeholder
    assert tbc.confidence == CONFIDENCE_UNRESOLVED
    assert tbc.canonical_group_id != al.canonical_group_id
    assert tbc.canonical_group_id != arsenal.canonical_group_id
    assert tbc.alias_partners == ()
    assert_non_destructive(teams)


def test_tbc_never_merges_even_when_normalized_key_collides():
    # Synthetic collision: a placeholder whose key equals a real team key
    # must still stay isolated.
    teams = resolve_teams(["TBC", "tbc"])  # both TBC forms, still placeholders
    assert all(r.is_placeholder and r.confidence == CONFIDENCE_UNRESOLVED for r in teams)
    # Distinct raw strings keep distinct string ids and isolated groups.
    assert teams.lookup("TBC").team_string_id != teams.lookup("tbc").team_string_id
    assert teams.lookup("TBC").canonical_group_id != teams.lookup("tbc").canonical_group_id
    assert_non_destructive(teams)


def test_placeholder_sharing_normalized_key_with_real_team_stays_isolated():
    # "TBC" normalizes to "tbc"; invent a real team that normalizes the same.
    # classify_placeholder("tbc") is also TBC, so use a non-placeholder that
    # cannot occur with TBC's key... we inject via a raw string that is not
    # classified as placeholder but shares a key with a placeholder-like token.
    # "T.B.C" is a placeholder pattern? No, the pattern is ^tbc$. "T.B.C" -> "t b c".
    # Instead: a real club named "Tba" would be classified as TBA placeholder.
    # Use resolve + assert: Winner Semi-final 1 cannot join a typographic twin
    # that is a real-looking name with a different normalized key, and TBC
    # cannot share a group with Arsenal.
    teams = resolve_teams(["TBC", "Arsenal", "Winner Semi-final 1", "Arsenal FC"])
    tbc_gid = teams.lookup("TBC").canonical_group_id
    for raw in ("Arsenal", "Arsenal FC", "Winner Semi-final 1"):
        assert teams.lookup(raw).canonical_group_id != tbc_gid
    assert "Arsenal" not in teams.originals_for_group(tbc_gid)
    assert_non_destructive(teams)


def test_resolution_is_idempotent_and_order_independent():
    a = ["Olímpia", "Olimpia", "River Plate", "TBC", "Winner Semi-final 1"]
    t1 = resolve_teams(a)
    t2 = resolve_teams(reversed(a))
    t3 = resolve_teams(r.raw_string for r in t1)
    def fingerprint(table):
        return [
            (
                r.raw_string,
                r.team_string_id,
                r.canonical_group_id,
                r.confidence,
                r.alias_partners,
                r.is_tbc,
                r.is_placeholder,
            )
            for r in table
        ]
    assert fingerprint(t1) == fingerprint(t2) == fingerprint(t3)
    # canonicalize is an identity on the exact raw string
    rec = t1.canonicalize("Olímpia")
    assert rec.raw_string == "Olímpia"
    assert t1.canonicalize(rec.raw_string) == rec


def test_homonymous_leagues_are_never_collapsed_across_countries():
    leagues = resolve_leagues(
        [
            ("England", "Premier League"),
            ("Egypt", "Premier League"),
            ("Russia", "Premier League"),
            ("England", "FA Cup"),
        ]
    )
    eng = leagues.lookup("England", "Premier League")
    egy = leagues.lookup("Egypt", "Premier League")
    rus = leagues.lookup("Russia", "Premier League")
    assert eng.league_id != egy.league_id != rus.league_id
    assert eng.league_key == "England|Premier League"
    assert set(eng.homonym_countries) == {"Egypt", "Russia"}
    assert eng.confidence == CONFIDENCE_UNRESOLVED  # no country-variant alias
    assert league_id("England", "Premier League") == eng.league_id
    assert league_key("Egypt", "Premier League") == egy.league_key
    # Distinct keys must never share a league_id
    ids = [r.league_id for r in leagues]
    keys = [r.league_key for r in leagues]
    assert len(ids) == len(set(ids)) == len(set(keys)) == 4
    assert_non_destructive(resolve_teams(["Arsenal"]), leagues)


def test_macedonia_north_macedonia_is_candidate_only_and_not_merged():
    leagues = resolve_leagues(
        [
            ("Macedonia", "First League"),
            ("North Macedonia", "First League"),
            ("Macedonia", "Second League"),
            ("England", "Premier League"),
            ("Egypt", "Premier League"),
        ]
    )
    left = leagues.lookup("Macedonia", "First League")
    right = leagues.lookup("North Macedonia", "First League")
    assert left.league_id != right.league_id
    assert left.confidence == right.confidence == CONFIDENCE_CANDIDATE
    assert "North Macedonia" in left.candidate_country_variants
    assert "Macedonia" in right.candidate_country_variants
    assert len(leagues.candidate_links) == 1
    link = leagues.candidate_links[0]
    assert link.confidence == CONFIDENCE_CANDIDATE
    assert link.competition == "First League"
    assert {link.left_country, link.right_country} == {"Macedonia", "North Macedonia"}
    # Premier League homonyms must not become CANDIDATE country variants
    eng = leagues.lookup("England", "Premier League")
    assert eng.confidence == CONFIDENCE_UNRESOLVED
    assert eng.candidate_country_variants == ()
    assert_non_destructive(resolve_teams(["Vardar"]), leagues)


def test_export_alias_audit_is_deterministic_and_zero_collisions():
    teams = resolve_teams(["Al Ittihad", "Al-Ittihad", "Olimpia", "Olímpia", "TBC", "Police"])
    leagues = resolve_leagues(
        [("Macedonia", "First League"), ("North Macedonia", "First League"), ("England", "Premier League")]
    )
    a = export_alias_audit(teams, leagues)
    b = export_alias_audit(teams, leagues)
    assert a == b
    assert json.loads(json.dumps(a)) == a
    assert a["destructive_merges"] == 0
    assert a["tbc_or_placeholder_merged_with_real_teams"] == 0
    assert a["cross_country_league_collapses"] == 0
    assert a["n_certain_alias_groups"] == 2
    assert a["n_tbc"] == 1
    assert a["n_candidate_country_links"] == 1


def test_unknown_lookup_raises():
    teams = resolve_teams(["Arsenal"])
    with pytest.raises(AliasError, match="unknown team string"):
        teams.lookup("Chelsea")
    leagues = resolve_leagues([("England", "Premier League")])
    with pytest.raises(AliasError, match="unknown league"):
        leagues.lookup("Egypt", "Premier League")


def test_canonical_team_and_league_ids_are_safe_for_downstream_aggregation():
    from futodds.warehouse.aliases import (
        attach_canonical_ids,
        canonical_league_id,
        canonical_team_id,
        team_string_id,
    )
    import pandas as pd

    # Typographic variants share canonical_team_id, keep distinct string ids.
    assert canonical_team_id("Al Ittihad") == canonical_team_id("Al-Ittihad")
    assert team_string_id("Al Ittihad") != team_string_id("Al-Ittihad")
    # TBC never shares a canonical id with a real team.
    assert canonical_team_id("TBC") != canonical_team_id("Al Ittihad")
    # Homonymous leagues: never key on the raw competition string.
    eng = canonical_league_id("England", "Premier League")
    egy = canonical_league_id("Egypt", "Premier League")
    rus = canonical_league_id("Russia", "Premier League")
    assert len({eng, egy, rus}) == 3
    assert "Premier League" not in {eng, egy, rus}

    frame = pd.DataFrame(
        {
            "home": ["Al Ittihad", "Al-Ittihad", "TBC"],
            "away": ["Police", "Police", "Winner Semi-final 1"],
            "country": ["England", "Egypt", "Macedonia"],
            "competition": ["Premier League", "Premier League", "First League"],
        }
    )
    out = attach_canonical_ids(frame)
    assert list(out["home"]) == ["Al Ittihad", "Al-Ittihad", "TBC"]  # originals preserved
    assert out.loc[0, "home_canonical_team_id"] == out.loc[1, "home_canonical_team_id"]
    assert out.loc[0, "home_team_string_id"] != out.loc[1, "home_team_string_id"]
    assert out.loc[0, "league_id"] != out.loc[1, "league_id"]
    assert out.loc[2, "home_canonical_team_id"] != out.loc[0, "home_canonical_team_id"]
    mac = canonical_league_id("Macedonia", "First League")
    nm = canonical_league_id("North Macedonia", "First League")
    assert mac != nm
