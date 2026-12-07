"""Chronological CSV lab expansion, with matched-model ranks and uncertainty."""
import argparse
from contextlib import ExitStack
import os
import json
from pathlib import Path

import numpy as np
import pandas as pd

from futodds.benchmark.walkforward_v2 import prepare_walkforward_frame, run_walkforward_v2
from futodds.engines.league_walkforward import (LAB_MODELS, MarketData, day_block_delta_ci, metrics, run_league_engines,
                                                run_stacked_engine)
from futodds.reconcile.certified_sample import prepare_certified_frame
if __package__:
    from .run_prematch_csv_pilot import COLS, verify
else:
    from run_prematch_csv_pilot import COLS, verify

MARKETS={"1x2_ft":("one_x_two",3),"over_under_2_5_ft":("o25",2),"btts_ft":("btts",2),
         "correct_score_ft":("cs",28),"over_under_0_5_ht":("ht05",2)}
PENDING={"1x2_ht":"NO_TESTED_ENGINE_PATH","asian_handicap":"NEEDS_PUSH_AND_SPLIT_SETTLEMENT_MODEL",
         "corners":"NEEDS_VERIFIED_TARGET_AND_PIT_FEATURES","cards":"NEEDS_VERIFIED_TARGET_AND_PIT_FEATURES"}
MIN_SAMPLE=50
N_BOOT=200
SEED=20261205


def probability(value, classes):
    if value is None:
        return np.full(classes,np.nan)
    p=np.asarray(value,dtype=float).ravel()
    if p.size==1 and classes==2:
        p=np.array([p[0],1-p[0]])
    if p.shape!=(classes,) or not np.isfinite(p).all() or np.any(p<0) or not np.isclose(p.sum(),1,atol=1e-8):
        raise ValueError("Invalid benchmark probability")
    return p


def vector_scores(probs,labels):
    return {**metrics(probs,labels),"accuracy":float(np.mean(np.argmax(probs,axis=1)==labels))}


def bootstrap_by_day(probs,labels,days,*,draws=N_BOOT,seed=SEED):
    """Use one aggregate row per score and bootstrap complete UTC match-day blocks."""
    unique=np.unique(days)
    if len(unique)<8:
        return {}
    members=[np.flatnonzero(days==d) for d in unique]
    rng=np.random.default_rng(seed)
    scores={name:[] for name in ("accuracy","brier","log_loss","ece")}
    for _ in range(draws):
        inds=np.concatenate([members[i] for i in rng.integers(0,len(members),size=len(members))])
        values=vector_scores(probs[inds],labels[inds])
        for name,value in values.items():
            if name in scores:
                scores[name].append(value)
    return {k:[float(x) for x in np.quantile(v,[.025,.975])] for k,v in scores.items()}


def common_table(candidates, y, days, test, *, min_n=MIN_SAMPLE):
    eligible=(y>=0) & test
    valid={name:np.isfinite(x).all(axis=1) for name,x in candidates.items()}
    paired=eligible.copy()
    for ok in valid.values():
        paired &= ok
    n=int(paired.sum())
    counts={k:int((v&eligible).sum()) for k,v in valid.items()}
    result={"eligible":int(eligible.sum()),"per_candidate":counts,"matched_n":n,
            "utc_day_blocks":int(len(np.unique(days[paired]))),"models":{}}
    if n<min_n:
        result["status"]="INSUFFICIENT_COMMON_SAMPLE_NO_RANK"
        return result
    for name,p in candidates.items():
        stats=vector_scores(p[paired],y[paired])
        stats["interval_95_utc_day_bootstrap"]=bootstrap_by_day(p[paired],y[paired],days[paired])
        result["models"][name]=stats
    result.update(status="DESCRIPTIVE_HOLDOUT_NOT_MODEL_PROMOTION",
                  descriptive_logloss_rank=sorted(result["models"],key=lambda k:(result["models"][k]["log_loss"],k)))
    return result


def paired_comparison(candidates, y, days, holdout, *, min_n=MIN_SAMPLE):
    """Match all available model/engine columns on exactly the same holdout rows."""
    baseline = "empirical_baseline"
    eligible = holdout & (y >= 0)
    matched = eligible.copy()
    valid = {}
    classes = candidates[baseline].shape[1]
    if np.any(y[eligible] >= classes):
        raise ValueError("Outcome outside the market class order")
    for name, p in candidates.items():
        if p.shape != (len(y), classes):
            raise ValueError("Candidate market class dimensions differ")
        valid[name] = ~np.isnan(p).all(axis=1)
        observed = p[eligible & valid[name]]
        if (not np.isfinite(observed).all() or np.any((observed < 0) | (observed > 1))
                or not np.allclose(observed.sum(axis=1), 1, rtol=0, atol=1e-8)):
            raise ValueError("Invalid holdout probability vector")
        matched &= valid[name]
    counts = {name: int((ok & eligible).sum()) for name, ok in valid.items()}
    blocks = int(len(np.unique(days[matched])))
    report = {"eligible": int(eligible.sum()), "matched_n": int(matched.sum()),
              "utc_day_blocks": blocks, "per_candidate": counts, "baseline": baseline,
              "scores": {}, "deltas_vs_baseline": {}}
    if len(candidates) < 2 or report["matched_n"] < min_n or blocks < 8:
        report["status"] = "INSUFFICIENT_COMMON_SAMPLE_NO_COMPARISON"
        return report
    actual = y[matched]
    idx = np.arange(len(actual))

    def loss(p):
        return (-np.log(np.clip(p[idx, actual], 1e-15, 1)),
                ((p - np.eye(p.shape[1])[actual]) ** 2).sum(axis=1))

    reference = loss(candidates[baseline][matched])
    for name, full in candidates.items():
        p = full[matched]
        report["scores"][name] = vector_scores(p, actual)
        if name != baseline:
            report["deltas_vs_baseline"][name] = {
                metric: day_block_delta_ci(a, b, days[matched], n_boot=N_BOOT, seed=SEED)
                for metric, a, b in zip(("log_loss", "brier"), loss(p), reference)
            }
    report["status"] = "DESCRIPTIVE_PAIRED_HOLDOUT_NOT_MODEL_PROMOTION"
    return report


def league_report(frame,anomalies,country,competition,*,record_stream=None,decision_lead_seconds=0):
    rows=frame.loc[(frame["country"]==country)&(frame["competition"]==competition),COLS]
    if not len(rows):
        return {"country":country,"competition":competition,"status":"NO_INPUT_ROWS","markets":{}}
    certified,_=prepare_certified_frame(rows,anomalies=anomalies)
    if not certified["is_certified_eval"].any():
        return {"country":country,"competition":competition,"status":"NO_ELIGIBLE_OUTCOMES","markets":{}}
    framed=prepare_walkforward_frame(certified,policy="next_day_utc",decision_lead_seconds=decision_lead_seconds)
    records=run_walkforward_v2(framed,models=LAB_MODELS)["records"]
    report={"country":country,"competition":competition,"input_rows":len(rows),
            "eligible_rows":int(certified["is_certified_eval"].sum()),"markets":{}}
    if not records:
        return report
    days=np.asarray([r["kickoff_utc_date"] for r in records])
    holdout=np.asarray([r["period"]=="independent_holdout" for r in records])
    cutoffs=pd.to_datetime([r["prediction_cutoff_utc"] for r in records],utc=True).as_unit("ns").asi8
    avail=pd.to_datetime([r["result_available_at_utc"] for r in records],utc=True).as_unit("ns").asi8
    leagues=np.asarray([r["league_id"] for r in records])
    for market,(key,k) in MARKETS.items():
        y=np.asarray([-1 if r["y"].get(key) is None else r["y"][key] for r in records],dtype="int64")
        base={m:np.vstack([probability((r["preds"].get(m) or {}).get(key),k) for r in records])
              for m in LAB_MODELS}
        md=MarketData(market,leagues,cutoffs,avail,y,base)
        solo=common_table(base,y,days,holdout)
        engine_predictions = {}
        if int((holdout&(y>=0)).sum())<MIN_SAMPLE or int(((~holdout)&(y>=0)).sum())<150:
            engine={"status":"INSUFFICIENT_HISTORY_OR_HOLDOUT_NO_RANK"}
        else:
            fits=run_league_engines(md,calibrators=("raw","temperature"),n_min_league=150,n_min_pooled=150,n_min_select=100)
            ensemble=run_stacked_engine(md,n_min_league=150,n_min_pooled=150)
            engine_predictions = {"monthly_selection_and_calibration": fits["engine"],
                                  "log_linear_ensemble": ensemble["engine"]}
            engine=common_table({"empirical_baseline": base["empirical_baseline"], **engine_predictions},
                                y,days,holdout)
        report["markets"][market]={"single_models":solo,"engines_and_ensembles":engine,
                                  "paired_all_candidates": paired_comparison(
                                      {**base, **engine_predictions}, y, days, holdout)}
        if record_stream is not None:
            for i,r in enumerate(records):
                if not holdout[i] or y[i]<0:
                    continue
                single={m:Q[i].tolist() for m,Q in base.items() if np.isfinite(Q[i]).all()}
                engines = {m: q[i].tolist() for m, q in engine_predictions.items() if np.isfinite(q[i]).all()}
                record_stream.write(json.dumps({"country":country,"competition":competition,
                    "market":market,"row_id":r["row_id"],"match_day_utc":r["kickoff_utc_date"],
                    "prediction_cutoff_utc":r["prediction_cutoff_utc"],"result_index":int(y[i]),
                    "single_models":single,"engines_and_ensembles":engines},allow_nan=False)+"\n")
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared",type=Path,required=True)
    parser.add_argument("--prepared-sha256",required=True)
    parser.add_argument("--anomalies",type=Path,required=True)
    parser.add_argument("--anomalies-sha256",required=True)
    parser.add_argument("--league",action="append",required=True,help="Exact country|competition; repeat to select multiple")
    parser.add_argument("--report",type=Path,required=True)
    parser.add_argument("--paired-report",type=Path,help="Optional aggregate-only all-candidate projection")
    parser.add_argument("--private-records",type=Path,help="Optional owner-only match-level output; never commit")
    parser.add_argument("--decision-lead-seconds",type=int,default=0,metavar="0..86400",
                        help="Positive pre-kickoff lead; zero preserves historic replay semantics")
    opt=parser.parse_args()
    if not 0 <= opt.decision_lead_seconds <= 86400:
        parser.error("--decision-lead-seconds must be between 0 and 86400")
    pairs=[tuple(x.split("|")) for x in opt.league]
    if any(len(x)!=2 or not all(x) for x in pairs) or len(set(pairs))!=len(pairs):
        raise SystemExit("Require distinct country|competition pairs")
    verify(opt.prepared,opt.prepared_sha256)
    verify(opt.anomalies,opt.anomalies_sha256)
    frame=pd.read_parquet(opt.prepared,columns=COLS)
    if frame["row_id"].isna().any() or frame["row_id"].duplicated().any():
        raise ValueError("Input row identities not unique")
    anomalies=pd.read_parquet(opt.anomalies,columns=["date_raw","home","away","competition","collision_class"])
    with ExitStack() as stack:
        private=None
        if opt.private_records:
            fd=os.open(opt.private_records,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            private=stack.enter_context(os.fdopen(fd,"w",encoding="utf-8"))
        leagues=[league_report(frame,anomalies,*pair,record_stream=private,
                               decision_lead_seconds=opt.decision_lead_seconds) for pair in pairs]
    result={"stage":"PREDICTIVE_PILOT_NOT_CERTIFIED",
            "availability":"ESTIMATED_NEXT_DAY_UTC_WITH_MIN_LAG","vendor":"NOT_RUN_TIMESTAMPS_NOT_VERIFIED",
            "minimum_common_holdout_n":MIN_SAMPLE,"bootstrap_draws":N_BOOT,"bootstrap_seed":SEED,
            "paired_delta_direction":"CANDIDATE_MINUS_EMPIRICAL_BASELINE_LOWER_LOSS_IS_BETTER",
            "unsupported_or_not_yet_tested":PENDING,
            "leagues":leagues}
    if opt.decision_lead_seconds:
        result["decision_lead_seconds"] = opt.decision_lead_seconds
    opt.report.write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    if opt.paired_report:
        public = {k: result[k] for k in ("stage", "availability", "vendor", "bootstrap_draws",
                                         "bootstrap_seed", "paired_delta_direction",
                                         "unsupported_or_not_yet_tested")}
        if opt.decision_lead_seconds:
            public["decision_lead_seconds"] = opt.decision_lead_seconds
        public["cells"] = [
            {"country": league["country"], "league": league["competition"], "market": market,
             **summary["paired_all_candidates"]}
            for league in leagues for market, summary in sorted(league["markets"].items())
        ]
        public["matched_match_market_rows"] = sum(cell["matched_n"] for cell in public["cells"])
        opt.paired_report.write_text(json.dumps(public, indent=2, sort_keys=True, allow_nan=False)
                                     + "\n", encoding="utf-8")



if __name__=="__main__":
    main()
