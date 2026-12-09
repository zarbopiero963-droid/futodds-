import unittest
from dataclasses import replace
from fractions import Fraction as F

from e19_match_replay_paper import (EntryIntent, PaperReplay, Quote, ReplayStep, Terminal,
                                   automatic_replay, replay_digest)

D="2026-01-02T00:"
def ts(t): return D+t+"Z"
def q(side="BACK",odds="3.00",**updates):
    return replace(Quote(ts("00:00"),"binary-1","yes",side,odds,"10","OPEN",True),**updates)


class PaperReplayTest(unittest.TestCase):
    def setUp(self):
        self.r=PaperReplay(max_quote_age_seconds=20,commission="0.05")
        self.r.seek(ts("00:10"))
        self.book=[q(),q("LAY","2.50")]
        self.args={"market":"binary-1","selection":"yes"}

    def ticket(self, side="BACK", stake="4", book=None, terminal=()):
        return self.r.record_virtual(self.book if book is None else book, terminal, side=side,
                                     stake=stake, **self.args)

    def test_exact_back_lay_win_loss_and_net_market_commission(self):
        self.assertEqual(self.ticket("BACK").loss_exposure,F(4))
        self.assertEqual(self.ticket("LAY","2").loss_exposure,F(3))
        before=Terminal(ts("00:15"),"binary-1","yes","WIN",True)
        self.assertFalse(self.r.statement(terminals=[before],**self.args)["settled"])
        self.r.seek(ts("00:15"))
        self.assertFalse(self.r.statement(terminals=[before],**self.args)["settled"])
        self.r.seek(ts("00:16"))
        got=self.r.statement(terminals=[before],**self.args)
        self.assertEqual((got["gross"],got["commission"],got["net"]),(F(5),F(1,4),F(19,4)))
        loss=self.r.statement(terminals=[replace(before,outcome="LOSE")],**self.args)
        self.assertEqual((loss["gross"],loss["commission"],loss["net"]),(-F(2),F(0),-F(2)))

    def test_void_terminal_and_unattested_partial_outcome(self):
        self.ticket()
        self.r.seek(ts("00:16"))
        t=Terminal(ts("00:15"),"binary-1","yes","VOID",True)
        void=self.r.statement(terminals=[t],**self.args)
        self.assertTrue(void["settled"])
        self.assertEqual(void["net"],F(0))
        for bad in ([replace(t,attested=False)],[replace(t,outcome="PARTIAL")],
                    [t,replace(t,outcome="WIN")],[replace(t,observed_at=ts("00:10"))]):
            report=self.r.statement(terminals=bad,**self.args)
            self.assertFalse(report["settled"])
            self.assertIsNone(report["net"])

    def test_exclusive_temporal_prefix_and_no_future_odds(self):
        future=q(odds="99",observed_at=ts("00:11"))
        exact=q(odds="77",observed_at=ts("00:10"))
        self.assertEqual(self.r.available_quote([future,exact,q()],(),side="BACK",**self.args),
                         self.r.available_quote([q()],(),side="BACK",**self.args))
        self.assertEqual(self.ticket(book=[future,exact,q()]).odds,F(3))
        self.r.seek(ts("00:11"))
        self.assertEqual(self.ticket(book=[future,exact,q()]).odds,F(77))

    def test_latest_partial_suspended_untrusted_and_ambiguous_never_fallback(self):
        for bad in (q(observed_at=ts("00:03"),depth_backer_stake=None),
                    q(observed_at=ts("00:03"),attested=False),
                    q(observed_at=ts("00:03"),book_status="SUSPENDED",side="*",selection="*"),
                    q(observed_at=ts("00:03"),odds="1")):
            self.assertIsNone(self.ticket(book=[bad,q()]))
        self.assertIsNone(self.ticket(book=[q(),q(odds="2.01")]))
        self.r.seek(ts("00:21"))
        self.assertIsNone(self.ticket())

    def test_manual_liquidity_is_bounded_and_rewind_is_new_retrospective_branch(self):
        self.assertIsNotNone(self.ticket(stake="8.24"))
        self.assertIsNone(self.ticket(stake="1.7601"))
        self.assertIsNotNone(self.ticket(stake="1.76"))
        self.r.seek(ts("00:09"))
        self.assertTrue(self.r.retrospective)
        self.assertEqual(self.r.statement(terminals=[],**self.args)["tickets"],0)
        self.assertTrue(self.ticket(stake="10").retrospective)
        self.r.seek(ts("00:19"))
        self.assertTrue(self.r.retrospective)

    def test_exact_stake_and_timezone_required(self):
        for malformed in (0.25,"1e2","-1","NaN","0"):
            with self.assertRaises(ValueError):
                self.ticket(stake=malformed)
        for ambiguous in ("2026-01-02T00:00:00","2026-01-02T00:00:00.0000001Z"):
            with self.assertRaises(ValueError):
                self.r.seek(ambiguous)

    def test_equal_automatic_manual_transcript_and_prefix_step(self):
        plan=(ReplayStep(ts("00:10"),"binary-1","yes","BACK",EntryIntent("4",maximum_odds="3.1")),
              ReplayStep(ts("00:11"),"binary-1","yes","LAY",EntryIntent("2",minimum_odds="2")),
              ReplayStep(ts("00:12"),"binary-1","yes","BACK",EntryIntent("1",maximum_odds="2")),
              ReplayStep(ts("00:16"),"binary-1","yes","BACK"))
        terminal=Terminal(ts("00:15"),"binary-1","yes","WIN",True)
        future=q(odds="19",observed_at=ts("00:14"))
        tape=[future,*self.book]
        manual=[self.r.advance(step,tape,[terminal]) for step in plan]
        auto=automatic_replay(plan,tape,[terminal],max_quote_age_seconds=20,commission="0.05")
        self.assertEqual(manual,auto["transcript"])
        self.assertEqual(replay_digest(manual),auto["sha256"])
        mutated=automatic_replay(plan[:3],[replace(future,odds="9"),*self.book],
                                 [replace(terminal,outcome="LOSE")],
                                 max_quote_age_seconds=20,commission="0.05")
        self.assertEqual(manual[:3],mutated["transcript"])
        self.assertEqual(manual[2]["decision"],"ODDS_OUTSIDE_INTENT")
        self.assertEqual(manual[-1]["statement"]["net"],"19/4")
        self.assertIsNone(manual[0]["statement"]["net"])
        with self.assertRaises(ValueError):
            automatic_replay(list(reversed(plan)),tape,[terminal],
                             max_quote_age_seconds=20,commission="0.05")
