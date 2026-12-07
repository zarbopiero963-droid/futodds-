#!/usr/bin/env python3
"""Read-only, SHA-pinned walk-forward pilot using FUTODDS's in-repo V2 models."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd

from futodds.benchmark.walkforward_v2 import prepare_walkforward_frame, run_walkforward_v2
from futodds.engines.league_walkforward import metrics
from futodds.reconcile.certified_sample import prepare_certified_frame

MODELS=("empirical_baseline","poisson","dixon_coles","dynamic_elo")
NAMES=("1","X","2")
COLS=["kickoff","home","away","country","competition","status","home_goals","away_goals",
      "ht_home_goals","ht_away_goals","season","source_row_num","source_member","row_id","is_tbc"]


def verify(path, expected):
    if not re.fullmatch(r"[a-f0-9]{64}",expected):
        raise ValueError("A trusted SHA-256 is required")
    with Path(path).open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=expected:
            raise ValueError("Input file does not match the authorized artifact")


def score_same_support(records):
    """Report only a matched, eligible OOS sample; don't select winners on it."""
    outputs={k:[] for k in MODELS}
    labels=[]
    for rec in records:
        y=rec["y"].get("one_x_two")
        if type(y) is not int or y not in range(3):
            continue
        vectors=[rec["preds"].get(k,{}).get("one_x_two") for k in MODELS]
        if any(v is None for v in vectors):
            continue
        vectors=[np.asarray(v,dtype=float) for v in vectors]
        if any(v.shape!=(3,) or not np.isfinite(v).all() or np.any(v<0) or not np.isclose(v.sum(),1,atol=1e-10)
               for v in vectors):
            raise ValueError("Model did not produce normalized 1X2 probabilities")
        labels.append(y)
        for k,v in zip(MODELS,vectors):
            outputs[k].append(v)
    y=np.asarray(labels,dtype=int)
    if not len(y):
        return {"n":0,"models":{}}
    report={}
    for k,data in outputs.items():
        p=np.stack(data)
        report[k]={**metrics(p,y), "accuracy":float(np.mean(np.argmax(p,axis=1)==y))}
    return {"n":int(len(y)),"models":report}


def run(prepared, anomalies, country, competition, *, examples_day=None):
    if prepared["row_id"].isna().any() or prepared["row_id"].duplicated().any():
        raise ValueError("Pilot input row identities are not unique")
    matched=prepared.loc[(prepared["country"]==country)&(prepared["competition"]==competition)].copy()
    if matched.empty:
        raise ValueError("Requested competition is absent")
    report={"input_rows":int(len(matched)),"competition":competition,"market":"1X2"}
    # Inputs have an explicit allowlist. No target-derived feature, stored vendor
    # probability, or quote can be silently added via the prepared table.
    certified, trace=prepare_certified_frame(matched[COLS],anomalies=anomalies)
    if not certified["is_certified_eval"].any():
        raise ValueError("No eligible historic fixtures")
    # Next UTC day plus conservative minimum lag, not a verified publication time.
    framed=prepare_walkforward_frame(certified,policy="next_day_utc")
    bench=run_walkforward_v2(framed,models=MODELS)
    recs=bench["records"]
    holdout=[x for x in recs if x["period"]=="independent_holdout"]
    if not holdout:
        raise ValueError("No eligible independent temporal holdout")
    cutoff=pd.Timestamp(holdout[0]["prediction_cutoff_utc"])
    altered=run_walkforward_v2(framed,models=MODELS,mutate_goals_after=cutoff)["records"]

    def predictions(records,before):
        return {r["row_id"]:tuple(tuple(r["preds"][m]["one_x_two"]) for m in MODELS)
                for r in records if (pd.Timestamp(r["prediction_cutoff_utc"])<=cutoff)==before}
    initial=predictions(recs,True)
    if not initial or initial!=predictions(altered,True):
        raise ValueError("Future result perturbation changed earlier forecasts")
    later,perturbed_later=predictions(recs,False),predictions(altered,False)
    effects=sum(later[k]!=perturbed_later[k] for k in later.keys() & perturbed_later.keys())
    if not effects:
        raise ValueError("Temporal perturbation is inconclusive; no later forecast changed")
    report["future_result_perturbation"]={"status":"PASS","forecasts_compared":len(initial),
                                           "later_forecasts_changed":effects,"cutoff_utc":cutoff.isoformat()}
    periods={k:score_same_support([r for r in recs if r["period"]==k])
             for k in ("oos_pre_holdout","independent_holdout")}
    report.update(
        eligible_rows=int(certified["is_certified_eval"].sum()),
        excluded_conflicts=int(trace["rows_excluded_unresolved_or_conflict"]),
        periods=periods, result_availability="ESTIMATED_NEXT_DAY_UTC_WITH_MIN_LAG",
        calibration="OOS_ECE_DESCRIPTIVE_NO_NEW_FIT",
        vendor_comparison="NOT_RUN_TIMESTAMPS_NOT_VERIFIED",
        certification="PREDICTIVE_PILOT_NOT_CERTIFIED", operational="NOT_RUN",
    )
    by_id=certified.set_index("row_id")
    examples=[]
    for r in sorted(recs,key=lambda x:(x["prediction_cutoff_utc"],x["row_id"]),reverse=True):
        selected=(r["kickoff_utc_date"]==examples_day if examples_day else r["period"]=="independent_holdout")
        if not selected or r["y"].get("one_x_two") is None:
            continue
        scores=r["preds"].get("poisson",{}).get("one_x_two")
        if scores is None:
            continue
        fixture=by_id.loc[r["row_id"]]
        examples.append({"date":r["kickoff_utc_date"],"home":str(fixture["home"]),"away":str(fixture["away"]),
                         "probability_poisson":[float(x) for x in scores],"result":NAMES[r["y"]["one_x_two"]],
                         "score":[int(fixture["home_goals"]),int(fixture["away_goals"])]})
        if len(examples)==3:
            break
    return report,examples


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared",type=Path,required=True)
    parser.add_argument("--prepared-sha256",required=True)
    parser.add_argument("--anomalies",type=Path,required=True)
    parser.add_argument("--anomalies-sha256",required=True)
    parser.add_argument("--country",required=True)
    parser.add_argument("--competition",required=True)
    parser.add_argument("--report",type=Path,required=True)
    parser.add_argument("--private-examples",type=Path)
    parser.add_argument("--examples-day",help="Optional ISO UTC day for private historical examples")
    args=parser.parse_args()
    verify(args.prepared,args.prepared_sha256)
    verify(args.anomalies,args.anomalies_sha256)
    frame=pd.read_parquet(args.prepared,columns=COLS)
    anomaly=pd.read_parquet(args.anomalies,columns=["date_raw","home","away","competition","collision_class"])
    report, examples=run(frame,anomaly,args.country,args.competition,examples_day=args.examples_day)
    args.report.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    if args.private_examples:
        with args.private_examples.open("x",encoding="utf-8") as out:
            json.dump(examples,out,indent=2)


if __name__=="__main__":
    main()
