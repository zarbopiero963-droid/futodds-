"""Private, read-only coverage audit of the approved CSV-derived PL-10 artifact."""
import argparse
from collections import Counter
from hashlib import file_digest
import json
from pathlib import Path
import re
import resource
import time
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

HEX=re.compile(r"[a-f0-9]{64}")


def market_map():
    m={
      "FT_1X2": ("FT",("ft_home","ft_draw","ft_away"),("home_win","draw","away_win")),
      "HT_1X2": ("HT",("ht_home","ht_draw","ht_away"),("home_win_ht","draw_ht","away_win_ht")),
      "FT_DNB": ("FT",("dnb_home","dnb_away"),()),
      "FT_DC": ("FT",("dc_home_draw","dc_home_away","dc_draw_away"),("dc_home_draw","dc_home_away","dc_draw_away")),
      "FT_BTTS": ("FT",("btts_yes","btts_no"),("btts_yes","btts_no")),
      "H1_BTTS": ("HT",("btts_1h_yes","btts_1h_no"),()),
      "H2_BTTS": ("HT",("btts_2h_yes","btts_2h_no"),()),
      "FT_CORRECT_SCORE":("FT",(),()),
      "HT_CORRECT_SCORE":("HT",(),()),
      "FT_ASIAN_HANDICAP":("FT",(),()),
      "FIRST_SCORER_SIDE":("NO_TIMELINE",(),("home_score_first","away_score_first","draw_score_first")),
      "FIRST_GOAL_TIME":("NO_TIMELINE",(),()),
      "FT_CARDS_COUNT":("CARD_COUNTS",(),()),
    }
    for line in ("0.5","1.5","2.5","3.5","4.5"):
        m["FT_TOTAL_"+line]=("FT",("over_"+line,"under_"+line),("over_"+line,"under_"+line))
    for half in ("1h","2h"):
        for line in ("0.5","1.5"):
            m[half.upper()+"_TOTAL_"+line]=("HT",("over_"+line+"_"+half,"under_"+line+"_"+half),
                                            ("over_0.5_ht",) if (half,line)==("1h","0.5") else ())
    for side in ("home","away"):
        for line in ("0.5","1.5"):
            m["FT_"+side.upper()+"_TOTAL_"+line]=("FT",(side+"_goals_over_"+line,side+"_goals_under_"+line),
                                                      (side+"_goals_over_"+line,))
    for line in ("4.5","5.5","6.5","7.5","8.5","9.5","10.5","11.5"):
        m["FT_CORNERS_"+line]=("CORNERS",(),("corners_over_"+line,))
    return m

MARKETS=market_map()
BASE=("match_entity_id","entity_confidence","entity_class","source_file_date","home","away","country",
      "competition","season","status","home_goals","away_goals","ht_home_goals","ht_away_goals",
      "corners_home","corners_away","yellow_cards_home","yellow_cards_away","red_cards_home","red_cards_away")

def digest(path,size):
    if path.is_symlink() or not path.is_file() or path.stat().st_size!=size:
        raise ValueError("unapproved file size/type")
    with path.open("rb") as f:return file_digest(f,"sha256").hexdigest()

def validate(path,pin):
    if not HEX.fullmatch(pin) or path.stat().st_size>512*1024 or digest(path,path.stat().st_size)!=pin:
        raise ValueError("invalid pinned PL-10 manifest")
    m=json.loads(path.read_bytes())
    if (m.get("schema")!="FUTODDS_PL10_REBUILD_PLAN/v1" or m.get("source")!="authorized PL-9 FEATURE_STORE"
            or m.get("mode")!="APPLY" or m.get("verdict")!="PASS" or m.get("uses_futodds_api") is not False
            or m.get("writes_official_master") is not False):
        raise ValueError("unsupported PL-10 provenance")
    a=[x for x in m["artifacts"] if x.get("name")=="matches_prepared.parquet"]
    if len(a)!=1: raise ValueError("ambiguous prepared artifact")
    a=a[0];file=path.parent/a["name"]
    if (not HEX.fullmatch(a["sha256"]) or type(a["bytes"]) is not int or not 1<=a["bytes"]<=256*1024**2
            or type(a["rows"]) is not int or not 1<=a["rows"]<=1_000_000 or a["rows"]!=m["source_rows"]
            or digest(file,a["bytes"])!=a["sha256"]):
        raise ValueError("PL-10 artifact bound or digest mismatch")
    return file,a

def truth(z):
    return pc.fill_null(z,False)

def conj(*parts):
    z=parts[0]
    for x in parts[1:]: z=pc.and_(z,x)
    return z

def disj(*parts):
    z=parts[0]
    for x in parts[1:]: z=pc.or_(z,x)
    return z

def n(bool_array):
    return pc.sum(bool_array).as_py() or 0

def valid_price(x):
    return conj(truth(pc.is_finite(x)),truth(pc.greater(x,1)))

def unit_probability(x):
    return conj(truth(pc.is_finite(x)),truth(pc.greater_equal(x,0)),truth(pc.less_equal(x,1)))

def percent_scale_candidate(x):
    return conj(truth(pc.is_finite(x)),truth(pc.greater(x,1)),truth(pc.less_equal(x,100)))

def count_nonneg(x):
    return truth(pc.greater_equal(x,0))

def market_fields(names, prefix, fields):
    fields=tuple(prefix+f for f in fields)
    present=tuple(f for f in fields if f in names)
    disposition=("FIELD_ABSENT" if not present else
                 "ALL_FIELDS_PRESENT" if len(present)==len(fields) else "PARTIAL_SCHEMA")
    return fields,present,disposition

def profile(path,artifact,msha):
    started=time.perf_counter()
    pa.set_cpu_count(1); pa.set_io_thread_count(1)
    f=pq.ParquetFile(path)
    names=set(f.schema_arrow.names)
    if f.metadata.num_rows!=artifact["rows"] or not set(BASE)<=names:
        raise ValueError("prepared schema or row count drift")
    needed=list(BASE); market={}
    for k,(outcome,odds,probs) in MARKETS.items():
        fields,present,disposition=market_fields(names,"odds_",odds)
        pfields,ppresent,pdisposition=market_fields(names,"prob_",probs)
        market[k]={"outcome_basis":outcome,"quote_schema":disposition,"quote_fields":fields,"quote_fields_present":present,
                   "archived_probability_schema":pdisposition,"probability_fields":pfields,
                   "probability_fields_present":ppresent,"stats":Counter()}
        needed.extend(present);needed.extend(ppresent)
    needed=list(dict.fromkeys(needed))
    co_sets={k:set() for k in ("countries","competitions_country","seasons_country_competition","team_labels_country","source_dates")}
    status=Counter(); rows=0; report=Counter(); ft_ids=set()
    for b in f.iter_batches(columns=needed,batch_size=4096):
        rows+=b.num_rows; cols={k:b.column(i) for i,k in enumerate(b.schema.names)}
        false=pa.array([False]*b.num_rows)
        full=conj(truth(pc.equal(cols["status"],"FT")),truth(pc.equal(cols["entity_confidence"],"CERTAIN")),
                  truth(pc.equal(cols["entity_class"],"SINGLETON")),truth(pc.not_equal(cols["match_entity_id"],"")),
                  count_nonneg(cols["home_goals"]), count_nonneg(cols["away_goals"]))
        ht=conj(full,count_nonneg(cols["ht_home_goals"]),count_nonneg(cols["ht_away_goals"]),
                truth(pc.less_equal(cols["ht_home_goals"],cols["home_goals"])),
                truth(pc.less_equal(cols["ht_away_goals"],cols["away_goals"])))
        corners=conj(full,count_nonneg(cols["corners_home"]),count_nonneg(cols["corners_away"]))
        cards=conj(full,*(count_nonneg(cols[k]) for k in ("yellow_cards_home","yellow_cards_away","red_cards_home","red_cards_away")))
        basis={"FT":full,"HT":ht,"CORNERS":corners,"CARD_COUNTS":cards,"NO_TIMELINE":false}
        status.update(cols["status"].to_pylist())
        for key,z in basis.items():report[key]+=n(z)
        ft_ids.update(cols["match_entity_id"].filter(full).to_pylist())
        for country,league,season,h,a,date in zip(*(cols[k].to_pylist() for k in ("country","competition","season","home","away","source_file_date"))):
            if country:
                co_sets["countries"].add(country)
                if league:co_sets["competitions_country"].add((country,league))
                if league and season:co_sets["seasons_country_competition"].add((country,league,season))
                for team in (h,a):
                    if team:co_sets["team_labels_country"].add((country,team))
            if isinstance(date,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",date):
                co_sets["source_dates"].add(date)
        valid_odds={k:valid_price(cols[k]) for k in needed if k.startswith("odds_")}
        valid_probs={k:unit_probability(cols[k]) for k in needed if k.startswith("prob_")}
        pct_like={k:percent_scale_candidate(cols[k]) for k in valid_probs}
        for x in market.values():
            present=x["quote_fields_present"]; pp=x["probability_fields_present"]; s=x["stats"]
            a=tuple(valid_odds[k] for k in present); p=tuple(valid_probs[k] for k in pp)
            outcome=basis[x["outcome_basis"]]
            s["score_or_outcome_rows"]+=n(outcome)
            qfull=conj(*a) if x["quote_schema"]=="ALL_FIELDS_PRESENT" else false
            if a:
                qany=disj(*a)
                s["any_valid_decimal_quote_rows"]+=n(qany)
                s["all_present_quote_cells_null_rows"]+=n(conj(*(pc.is_null(cols[k]) for k in present)))
                s["any_nonnull_invalid_quote_rows"]+=n(disj(*(conj(pc.is_valid(cols[k]),pc.invert(valid_odds[k])) for k in present)))
            s["complete_valid_decimal_quotes_rows"]+=n(qfull)
            s["complete_quotes_and_outcome_rows"]+=n(conj(qfull,outcome))
            if p:
                s["any_archived_unit_probability_rows"]+=n(disj(*p))
                s["any_archived_value_gt_1_le_100_rows"]+=n(disj(*(pct_like[k] for k in pp)))
                s["any_finite_archived_value_rows"]+=n(disj(*(truth(pc.is_finite(cols[k])) for k in pp)))
            if x["archived_probability_schema"]=="ALL_FIELDS_PRESENT":
                s["all_mapped_archived_unit_probabilities_rows"]+=n(conj(*p))
    if rows!=artifact["rows"]:
        raise ValueError("prepared row tally drift")
    date=co_sets["source_dates"]
    return {"source_kind":"PREMATCH_CSV_DERIVED_PL10","manifest_sha256":msha,
            "artifact_sha256":artifact["sha256"],"rows":rows,"columns":len(names),
            "projected_columns":len(needed),"reported_ft_status_rows":status["FT"],
            "outcome_basis_counts":dict(report),"distinct_eligible_internal_ids":len(ft_ids),
            "label_coverage":{k:len(v) for k,v in co_sets.items()},
            "min_source_date_label":min(date) if date else None,"max_source_date_label":max(date) if date else None,
            "markets":market,"quote_criterion":"FINITE_DECIMAL_STRICTLY_GREATER_THAN_ONE",
            "probability_criterion":"ARCHIVED_FINITE_IN_[0,1]_NOT_NEW_FORECAST_OR_CALIBRATION",
            "percent_scale_diagnostic":"GT_1_LE_100_IS_ONLY_A_SCALE_HINT_NO_CONVERSION",
            "quote_timestamps_attested":False,"regulated_market_outcomes_attested":False,
            "elapsed_seconds":time.perf_counter()-started,"peak_mib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024}

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--pl10-manifest",nargs=2,required=True,metavar=("SHA256","FILE"))
    pin,p=a.parse_args().pl10_manifest
    f,artifact=validate(Path(p),pin)
    print(json.dumps(profile(f,artifact,pin),sort_keys=True,allow_nan=False))
if __name__=="__main__":
    main()
