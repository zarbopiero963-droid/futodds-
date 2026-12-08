import unittest
from collector_policy import plan


class PolicyTest(unittest.TestCase):
    def test_unanswered_is_not_replayed(self):
        j=[("a","REQUESTED",100,None)]
        self.assertEqual(plan("a",j,500,2,60),("REQUESTED",None))

    def test_no_overrun_exact_expiry(self):
        j=[("a","REQUESTED",100,None),("b","REQUESTED",110,None)]
        self.assertEqual(plan("c",j,159,2,60),("DEFERRED",160))
        self.assertEqual(plan("c",j,160,2,60),("ELIGIBLE_OFFLINE",160))
        with self.assertRaises(ValueError):
            plan("c",j+[("c","REQUESTED",159,None)],160,2,60)

    def test_throttle_is_global_and_never_early(self):
        j=[("a","REQUESTED",100,None),("a","THROTTLED",102,30)]
        self.assertEqual(plan("b",j,120,5,60),("DEFERRED",132))
        self.assertEqual(plan("b",j,132,5,60),("ELIGIBLE_OFFLINE",132))

    def test_verified_not_replayed_and_pin_required(self):
        j=[("a","REQUESTED",100,None)]
        with self.assertRaises(ValueError):
            plan("a",j+[("a","VERIFIED",102,None)],120,5,60)
        j += [("a","VERIFIED",102,"a"*64)]
        self.assertEqual(plan("a",j,120,5,60),("VERIFIED",None))

    def test_timestamp_domain_and_order(self):
        for stamp in (float("inf"), float("nan"), True, -1):
            with self.subTest(stamp=stamp), self.assertRaises(ValueError):
                plan("a",[("a","REQUESTED",stamp,None)],200,5,60)
        with self.assertRaises(ValueError):
            plan("a",[("a","REQUESTED",110,None),("b","REQUESTED",109,None)],120,5,60)
        with self.assertRaises(ValueError):
            plan("a",[],True,5,60)

    def test_retry_exhausted(self):
        j=[]
        for at in (100,110,120):
            j.extend((("a","REQUESTED",at,None),("a","TRANSIENT",at+1,1)))
        self.assertEqual(plan("a",j,150,5,60),("EXHAUSTED",None))

    def test_strict_kind_and_bounded_journal(self):
        for log in (None, {}, [("a", [], 100, None)], [("a", "REQUESTED", 100, None)]*10_001):
            with self.subTest(kind=type(log)), self.assertRaises(ValueError):
                plan("a", log, 120, 5, 60)

    def test_many_expirations_and_pending_lock_are_independent(self):
        journal = [(f"a{i}", "REQUESTED", 60*i + 100, None) for i in range(5000)]
        last = journal[-1][2]
        self.assertEqual(plan("b", journal, last + 59, 1, 60), ("DEFERRED", last + 60))
        self.assertEqual(plan("b", journal, last + 60, 1, 60), ("ELIGIBLE_OFFLINE", last + 60))
        self.assertEqual(plan("a0", journal, last + 60, 1, 60), ("REQUESTED", None))


if __name__ == "__main__":
    unittest.main()
