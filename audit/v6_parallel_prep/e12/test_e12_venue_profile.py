from dataclasses import replace
from fractions import Fraction
import unittest

from e12_asof import JoinContractError
from e12_venue_profile import CompletedMatch, MAX_ROWS, venue_profile

ARG = dict(team="T", competition="L", cutoff_utc="2025-01-08T10:00:00Z",
           target_kickoff_utc="2025-01-08T11:00:00Z", window=2)


def row(day, hg, ag, *, away=False, **kw):
    d=f"{day:02d}"
    r = CompletedMatch(d,"L","R" if away else "T","T" if away else "R",
                       f"2025-01-{d}T10:00:00Z",f"2025-01-{d}T12:00:00Z","VERIFIED",hg,ag)
    return replace(r, **kw)


class VenueProfileTests(unittest.TestCase):
    def test_latest_window_independent_per_venue_and_revision(self):
        newest = row(6,1,1,away=True)
        changed = replace(newest,away_goals=3,published_utc="2025-01-07T12:00:00Z")
        games = [row(3,0,2,away=True),row(4,3,1),row(1,99,1),newest,row(2,2,2),changed]
        out = venue_profile(reversed(games),**ARG)
        home,away = out["venues"]["home"],out["venues"]["away"]
        self.assertEqual((home["games"],home["points"],home["goals_for"],home["goals_against"]),(2,4,5,3))
        self.assertEqual((away["games"],away["points"],away["goals_for"],away["goals_against"]),(2,6,5,1))
        self.assertEqual(home["goals_against_per_match"],float(Fraction(3,2)))
        self.assertEqual(away["points_per_match"],3.)
        self.assertFalse(out["provider_pit_verified"])

    def test_holdout_revision_future_and_same_cutoff_no_effect(self):
        earlier = row(2,2,1)
        baseline = venue_profile([earlier],**ARG)
        hidden = [
            replace(earlier,home_goals=70,published_utc=ARG["cutoff_utc"]),
            replace(earlier,home_goals=90,published_utc="2025-01-08T10:00:00.1Z"),
            row(9,8,1),
            row(4,0,20,competition="OTHER"),
        ]
        self.assertEqual(venue_profile(hidden+[earlier],**ARG),baseline)
        self.assertIsNone(baseline["venues"]["away"]["points_per_match"])

    def test_research_remains_opt_in_and_labeled(self):
        inferred = row(2,2,1,status="INFERRED")
        unknown = row(3,20,0,status="UNKNOWN",published_utc=None)
        self.assertEqual(venue_profile([inferred,unknown],**ARG)["venues"]["home"]["games"],0)
        result = venue_profile([inferred,unknown],**ARG,research_estimated=True)
        self.assertEqual(result["scope"],"ASSUMED_SOURCE_DAY_RESEARCH_ONLY")
        self.assertEqual(result["venues"]["home"]["games"],1)
        self.assertFalse(result["provider_pit_verified"])

    def test_ambiguity_fails_closed_only_for_eligible_revisions(self):
        one = row(2,1,2)
        for two in [replace(one,published_utc="2025-01-02T12:00:00.0Z"),
                    replace(one,away="XX",published_utc="2025-01-03T08:00:00Z"),
                    replace(one,home="XX",published_utc="2025-01-03T08:00:00Z"),
                    replace(one,fixture="different")]:
            with self.subTest(two=two),self.assertRaises(JoinContractError):
                venue_profile([one,two],**ARG)

    def test_invalid_cutoff_score_publication_identity_and_cap(self):
        for bad in [row(2,True,0),row(2,101,0),row(2,0,0,fixture=" "),row(2,0,0,published_utc="2025-01-02T09:00:00Z")]:
            with self.subTest(bad=bad),self.assertRaises(JoinContractError):
                venue_profile([bad],**ARG)
        with self.assertRaisesRegex(JoinContractError,"cutoff"):
            venue_profile([],**(ARG | {"cutoff_utc": ARG["target_kickoff_utc"]}))
        with self.assertRaisesRegex(JoinContractError,"row limit"):
            venue_profile((row(2,1,1,competition="OTHER") for _ in range(MAX_ROWS+2)),**ARG)


if __name__ == "__main__":
    unittest.main()
