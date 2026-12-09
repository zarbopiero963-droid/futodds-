import unittest
from unittest.mock import patch

from e08_id23_all_cohorts import FAILS, engine, independent_masses, top_audit


class TopNTests(unittest.TestCase):
    def assert_audited(self,r):
        self.assertTrue(all(r[k]==0 for k in FAILS),r)

    def test_exact_zero_tie_and_no_rescale(self):
        r=top_audit(0.,0.)
        self.assert_audited(r)
        self.assertEqual(r["top_n_queries_covering_binary_ties"],3)
        got=engine.correct_score_engine(0.,0.,model="independent_poisson",top_n=3)
        self.assertEqual(list(got),["0-0","0-1","0-2"])

    def test_overflow_bins_are_conditional_not_model_tail(self):
        r=top_audit(5.,4.)
        self.assert_audited(r)
        self.assertEqual(r["overflow_bin_checks_included_in_full"],3)
        ref,tail=independent_masses(5.,4.,8)
        self.assertTrue(tail>0 and min(ref[k] for k in ("AOH","AOA","AOD"))>0)
        self.assertTrue(all(independent_masses(5.,4.,4)[0][k]==0 for k in ("AOH","AOA","AOD")))
        self.assert_audited(top_audit(5.,4.,4))

    def test_tied_reordering_mutation_keeps_masses_but_is_caught(self):
        original=engine.correct_score_engine
        def wrong(*a,**kwargs):
            result=original(*a,**kwargs)
            keys=list(result)
            if kwargs.get("top_n")==3:
                keys[1:]=reversed(keys[1:])
            return {k:result[k] for k in keys}
        with patch.object(engine,"correct_score_engine",wrong):
            result=top_audit(0.,0.)
        self.assertEqual(result["top_n_order_failures"],1)
        self.assertEqual(result["top_n_mass_failures"],0)

    def test_rescaling_selected_mass_mutation_is_caught(self):
        original=engine.correct_score_engine
        def wrong(*a,**kwargs):
            result=original(*a,**kwargs)
            if kwargs.get("top_n")==3:
                mass=sum(result.values())
                result={k:v/mass for k,v in result.items()}
            return result
        with patch.object(engine,"correct_score_engine",wrong):
            result=top_audit(.7,1.3)
        self.assertEqual(result["top_n_order_failures"],0)
        self.assertEqual(result["top_n_mass_failures"],3)

    def test_contract_raises_for_bad_ranks_and_means(self):
        for rank in (True,0,29,1.5,"3"):
            with self.assertRaises(engine.EngineError):
                engine.correct_score_engine(1.,1.,top_n=rank)
        for v in (-1.,float("nan"),float("inf")):
            with self.assertRaises(engine.EngineError):
                engine.correct_score_engine(v,1.,top_n=3)
