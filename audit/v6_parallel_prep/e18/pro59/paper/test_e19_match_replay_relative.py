import unittest

from e19_match_replay_paper import EntryIntent
from e19_match_replay_relative import RelativePaperReplay, RelativeQuote, RelativeStep, RelativeTerminal


class RelativeReplayTests(unittest.TestCase):
    def setUp(self):
        self.obs=[RelativeQuote(0,"binary","yes","BACK","2.20","8","OPEN",True),
                  RelativeQuote(3_000_000,"binary","yes","BACK","9","8","OPEN",True)]
        self.terms=[RelativeTerminal(4_000_000,"binary","yes","WIN",True)]

    def step(self,t,entry=None):
        return RelativeStep(t,"binary","yes","BACK",entry)

    def test_archive_strict_prefix_diagnostic_but_no_fill_or_settlement(self):
        r=RelativePaperReplay(max_quote_age_seconds=20,commission="0.05")
        out=r.advance(self.step(3_000_000,EntryIntent("5")),self.obs,self.terms)
        self.assertEqual(out["diagnostic_quote"]["odds"],"2.20")
        self.assertFalse(out["diagnostic_quote"]["executable"])
        self.assertIsNone(out["quote"])
        self.assertEqual(out["decision"],"ARCHIVE_EVIDENCE_UNQUALIFIED")
        self.assertFalse(out["pit_certified"])
        self.assertNotIn("2000-",str(out))
        with self.assertRaises(ValueError):
            r.advance(self.step(3_000_000),self.obs,self.terms)
        r.seek(2_999_999)
        self.assertTrue(r.advance(self.step(3_000_000),self.obs,self.terms)["statement"]["retrospective"])
        out=r.advance(self.step(5_000_000),self.obs,self.terms)
        self.assertIsNone(out["diagnostic_quote"])
        self.assertFalse(out["statement"]["settled"])

    def test_synthetic_relative_can_drive_same_paper_engine(self):
        r=RelativePaperReplay(max_quote_age_seconds=20,commission="0.05",synthetic=True)
        a=r.advance(self.step(1_000_000, EntryIntent("5")),self.obs,self.terms)
        self.assertEqual(a["ticket"], {"stake":"5","loss_exposure":"5"})
        self.assertFalse(a["statement"]["settled"])
        self.assertEqual(a["quote"]["elapsed_us"],0)
        b=r.advance(self.step(5_000_000),self.obs,self.terms)
        self.assertEqual(b["statement"]["net"],"57/10")
