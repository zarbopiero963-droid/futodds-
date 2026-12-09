"""Synthetic audit of real V6 calibration/selection and E15 pairing."""
import unittest
import numpy as np
from futodds.engines.league_walkforward import MarketData, run_league_engines
from paired_calibration_receipt import compare

class E15TemporalTest(unittest.TestCase):
    def test_equal_or_later_publication_cannot_change_march_outputs(self):
        day=np.datetime64("2026-01-01","ns")+np.arange(90).astype("timedelta64[D]")
        cutoff=day.astype("int64")
        target=int(np.datetime64("2026-03-01","ns").astype("int64"))
        valid=cutoff>=target
        avail=cutoff+6*3600*10**9
        boundary=np.flatnonzero(cutoff<target)[-1]
        avail[boundary]=target
        y=np.resize([0,1,1,0,1,0,0],90)
        y_changed=y.copy()
        changed=avail>=target
        y_changed[changed]=1-y_changed[changed]
        q=.25+(np.arange(90)%13)*.04
        def run(labels):
            data=MarketData("fixture",np.repeat("fixture-league",90),cutoff,avail,labels,
                            {"a":np.column_stack((q,1-q)),"b":np.column_stack((1-q,q))})
            return run_league_engines(data,calibrators=("raw","temperature"),
                                      n_min_league=10,n_min_pooled=10,n_min_select=10)
        before,after=run(y),run(y_changed)
        self.assertTrue(np.isfinite(before["engine"][valid]).all())
        self.assertTrue(np.all(before["choice"][valid]!=""))
        self.assertFalse(np.allclose(before["preds"][("a","temperature")][valid,1],(1-q)[valid]))
        np.testing.assert_array_equal(before["choice"][valid],after["choice"][valid])
        np.testing.assert_array_equal(before["engine"][valid],after["engine"][valid])
        for key in before["preds"]:
            np.testing.assert_array_equal(before["preds"][key][valid],after["preds"][key][valid])
        folds=[("2026-01-20T00:00:00Z","2026-01-21T00:00:00Z","2026-02-28T00:00:00Z",
                 "2026-03-01T00:00:00Z","2026-04-01T00:00:00Z")]
        def es(out, label):
            return [(0,"fixture-league","fixture",str(i),str(day[i])+"Z",str(float(out[i,1])),int(label[i]))
                    for i in np.flatnonzero(valid)]
        out=before["engine"]
        first=compare(folds,es(out,y),es(after["engine"],y))
        alternate=compare(folds,es(out,y_changed),es(after["engine"],y_changed),
                          expected_frozen_forecast_sha256=first["frozen_forecast_sha256"])
        self.assertEqual(alternate["frozen_forecast_pin"], "MATCHED")
        self.assertEqual(first["cohort_sha256"],alternate["cohort_sha256"])
        self.assertEqual(first["frozen_forecast_sha256"],alternate["frozen_forecast_sha256"])
        self.assertNotEqual(first["scoring_labels_sha256"],alternate["scoring_labels_sha256"])
        self.assertEqual(sum(b["n"] for b in first["strata"][0]["candidate"]),int(valid.sum()))
        self.assertNotEqual(first["strata"],alternate["strata"])
        self.assertFalse(first["promotion"])
