from dataclasses import replace
from datetime import datetime, timedelta, timezone
import unittest
from zoneinfo import ZoneInfo

from historical_form import QUARANTINED, Result, calculate


class HistoricalFormTest(unittest.TestCase):
    def setUp(self):
        self.date = datetime(2026, 8, 1, tzinfo=timezone.utc)
        self.results = [Result(str(i), "A", "H", "P", self.date+timedelta(days=i),
                               self.date+timedelta(days=i,hours=2), "VERIFIED", i, 1)
                        for i in range(5)]
        self.kw = dict(league="A", team="H", cutoff=self.date+timedelta(days=6),
                       kickoff=self.date+timedelta(days=6, minutes=1))

    def test_exact_oracle_and_alias(self):
        result = calculate(self.results, **self.kw)
        self.assertAlmostEqual(result["values"]["I23"], 2/(2+2.5**0.5))
        self.assertEqual(result["values"]["I23"], result["values"]["I42"])
        self.assertEqual(result["values"]["I43"], 1)
        self.assertTrue(QUARANTINED.isdisjoint(result["values"]))

    def test_future_and_cutoff_boundary(self):
        late = replace(self.results[0], key="f", available_at=self.kw["cutoff"], hg=1000)
        stranger = replace(self.results[0], league="B", key="g", hg=1001)
        self.assertEqual(calculate(self.results, **self.kw),
                         calculate(self.results+[late,stranger], **self.kw))

    def test_delay_requires_research_opt_in(self):
        self.results[0] = replace(self.results[0], availability="ESTIMATED_RESEARCH_ONLY")
        with self.assertRaisesRegex(ValueError, "research only"):
            calculate(self.results, **self.kw)
        out = calculate(self.results, **self.kw, research_estimates=True)
        self.assertEqual(out["status"], "ASSUMED_AVAILABILITY_RESEARCH_ONLY")
        self.assertEqual(out["estimated"], 1)

    def test_no_history_zero_mean_and_duplicate(self):
        self.assertEqual(calculate(self.results[:4], **self.kw)["values"], {})
        self.assertIsNone(calculate([replace(r, hg=0) for r in self.results], **self.kw)["values"]["I23"])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            calculate(self.results+self.results[:1], **self.kw)

    def test_fall_back_fold_excludes_later_delivery(self):
        rome = ZoneInfo("Europe/Rome")
        cutoff = datetime(2026, 10, 25, 2, 30, tzinfo=rome, fold=0)
        kickoff = datetime(2026, 10, 25, 2, 45, tzinfo=rome, fold=1)
        later = replace(self.results[0], key="later",
                        kickoff=datetime(2026, 10, 25, 2, 0, tzinfo=rome, fold=0),
                        available_at=datetime(2026, 10, 25, 2, 15, tzinfo=rome, fold=1), hg=999)
        kw = {**self.kw, "cutoff": cutoff, "kickoff": kickoff}
        self.assertEqual(calculate(self.results, **kw), calculate(self.results+[later], **kw))
        # Wall clock falls back between decision and fixture kickoff.
        self.assertEqual(calculate(self.results, **{**kw, "kickoff": later.available_at}),
                         calculate(self.results, **kw))

    def test_fall_back_fold_admits_earlier_delivery(self):
        rome = ZoneInfo("Europe/Rome")
        cutoff = datetime(2026, 10, 25, 2, 15, tzinfo=rome, fold=1)
        kickoff = datetime(2026, 10, 25, 2, 45, tzinfo=rome, fold=1)
        earlier = replace(self.results[0], key="earlier",
                          kickoff=datetime(2026, 10, 25, 2, 45, tzinfo=rome, fold=0),
                          available_at=datetime(2026, 10, 25, 2, 55, tzinfo=rome, fold=0),
                          hg=999)
        kw = {**self.kw, "cutoff": cutoff, "kickoff": kickoff}
        self.assertNotEqual(calculate(self.results, **kw), calculate(self.results+[earlier], **kw))
        duplicate = replace(earlier, key="same_in_utc", kickoff=earlier.kickoff.astimezone(timezone.utc))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            calculate(self.results+[earlier,duplicate], **kw)

    def test_shuffled_latest_five_mixed_home_away(self):
        # First two large observations must not enter the latest-five window.
        pairs = [(80, 90), (50, 40), (1, 0), (3, 4), (2, 1), (6, 2), (0, 3)]
        rows = []
        for i, (gf, ga) in enumerate(pairs):
            k = self.date + timedelta(days=i)
            teams, score = (("H", "P"), (gf, ga)) if i % 2 == 0 else (("P", "H"), (ga, gf))
            rows.append(Result(str(i), "A", *teams, k, k+timedelta(hours=2), "VERIFIED", *score))
        cutoff = self.date + timedelta(days=8)
        out = calculate([rows[i] for i in [3,0,6,2,4,1,5]],
                        **{**self.kw, "cutoff": cutoff, "kickoff": cutoff+timedelta(minutes=1)})
        # Latest GF=[1,3,2,6,0], mean=2.4, sample variance=5.3;
        # latest GA=[0,4,1,2,3], mean=2, sample variance=2.5.
        self.assertAlmostEqual(out["values"]["I23"], 2.4/(2.4+5.3**0.5))
        self.assertAlmostEqual(out["values"]["I43"], 2/(2+2.5**0.5))

    def test_reject_empty_identity_missing_nonfinite_and_old_estimate(self):
        for delta in ({"key": " "}, {"away": ""}, {"hg": float("nan")},
                      {"ag": float("inf")}, {"hg": True}, {"ag": -1}):
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                calculate([replace(self.results[0], **delta)]+self.results[1:], **self.kw)
        for field in ("league", "team"):
            with self.assertRaisesRegex(ValueError, "stable"):
                calculate(self.results, **{**self.kw, field: ""})
        older = replace(self.results[0], key="old", kickoff=self.date-timedelta(days=2),
                        available_at=self.date-timedelta(days=1), availability="ESTIMATED_RESEARCH_ONLY")
        with self.assertRaisesRegex(ValueError, "research only"):
            calculate([older]+self.results, **self.kw)

    def test_strict_kickoff_and_timezone(self):
        with self.assertRaisesRegex(ValueError, "strictly"):
            calculate(self.results, **{**self.kw, "cutoff": self.kw["kickoff"]})
        with self.assertRaisesRegex(ValueError, "availability"):
            calculate([replace(self.results[0], available_at=self.date.replace(tzinfo=None))],
                      **self.kw)


if __name__ == "__main__":
    unittest.main()
