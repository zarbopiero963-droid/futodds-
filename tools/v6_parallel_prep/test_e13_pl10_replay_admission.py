"""Synthetic fixtures must never upgrade local PL10 labels to PIT evidence."""
from datetime import datetime
import unittest

from e13_pl10_replay_admission import audit


def row(key, *, clock="2026-01-02T00:00:00+00:00", **updates):
    return dict(dict(match_entity_id=key, entity_confidence="CERTAIN",
                     kickoff=datetime.fromisoformat(clock), is_tbc=False,
                     is_primary=True, is_history_eligible=True,
                     is_eval_eligible=True, status="FT", home_goals=2,
                     away_goals=1), **updates)


class AdmissionTests(unittest.TestCase):
    def test_only_structural_and_no_score_leaks(self):
        report = audit([row("first-provisional-id"), row("duplicate"), row("duplicate"),
                        row("ambiguous", entity_confidence="UNRESOLVED"),
                        row("penalties", status="FT_PEN"), row("invalid", away_goals=True),
                        row("non-primary", is_primary=False), row("tbc", is_tbc=True)])
        self.assertEqual(report["source_counts"]["structural_ft"], 5)
        self.assertEqual(report["provisional_unique_candidates"], 1)
        self.assertEqual(report["provisional_duplicate_rows"], 2)
        self.assertEqual(report["authentic_outcomes_admitted"], 0)
        self.assertIsNone(report["first_pronosticable"])
        self.assertFalse(report["pit_certified"])
        self.assertNotIn("first-provisional-id", str(report))
        self.assertNotIn("home_goals", str(report))

    def test_time_aliases_tie_independent_of_physical_order(self):
        rows = [row("new", clock="2026-01-03T00:00:00+00:00"),
                row("old"), row("old-b", clock="2026-01-01T22:00:00-02:00"),
                row("unknown", kickoff=None)]
        report = audit(rows)
        self.assertEqual(report, audit(reversed(rows)))
        self.assertEqual(report["earliest_ties"], 2)
        self.assertEqual(report["earliest_kickoff"], "2026-01-02T00:00:00+00:00")
        self.assertEqual(report["latest_ties"], 1)
        self.assertEqual(report["source_counts"]["missing_kickoff"], 1)
        self.assertEqual(report["provisional_unique_candidates"], 3)
