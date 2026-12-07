"""Public software checks. Real pilot fixtures remain in the private warehouse."""
from pathlib import Path
import runpy

import pytest

ROOT=Path(__file__).resolve().parents[2]
PILOT=runpy.run_path(str(ROOT/"scripts/run_prematch_csv_pilot.py"))
MATRIX=runpy.run_path(str(ROOT/"scripts/v6_certification_matrix.py"))


def test_five_certification_stages_preserve_baselines_and_not_run():
    slots,units=MATRIX["generate"](ROOT)
    assert len({x["slot_id"] for x in slots})==511
    assert len({x["roadmap_id"] for x in units})==50
    assert sum(x["code"]=="NO" for x in slots)==44
    assert all(x["predictive_oos_certified"]=="NO" for x in slots)
    assert all(x["operational"] in {"DEFERRED_LIVE","NOT_ATTESTED_PREMATCH_OPERATION"} for x in slots)


def test_comparison_uses_same_matches_for_all_four_models():
    rows=[{"y":{"one_x_two":0},"preds":{k:{"one_x_two":[1,0,0]} for k in PILOT["MODELS"]}},
          {"y":{"one_x_two":1},"preds":{PILOT["MODELS"][0]:{"one_x_two":[0,1,0]}}}]
    report=PILOT["score_same_support"](rows)
    assert report["n"]==1
    assert all(x["accuracy"]==1 and x["brier"]==0 and x["log_loss"]==0
               for x in report["models"].values())


def test_untrusted_or_changed_inputs_fail_closed(tmp_path):
    p=tmp_path/"fixture.parquet"
    p.write_bytes(b"fixture")
    with pytest.raises(ValueError,match="trusted SHA-256"):
        PILOT["verify"](p,"incorrect")
    with pytest.raises(ValueError,match="does not match"):
        PILOT["verify"](p,"a"*64)
