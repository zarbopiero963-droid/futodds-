"""Private, read-only projection of one archived LIVE event; aggregate output only."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import time

MARKETS = {"MATCH_ODDS", "BOTH_TEAMS_TO_SCORE", "OVER_UNDER_25"}
SELECTIONS = {
    "BOTH_TEAMS_TO_SCORE": {"yes":"YES", "no":"NO"},
    "OVER_UNDER_25": {"over 2.5 goals":"OVER_25", "under 2.5 goals":"UNDER_25"},
}
LABELS = {"MATCH_ODDS": frozenset({"HOME", "DRAW", "AWAY"}),
          **{key: frozenset(value.values()) for key,value in SELECTIONS.items()}}
MATCH_FIELDS = ["id","event_id","captured_at","time_status","timer_tm","home_name","away_name","scores","ht_score","stats","bf_odds"]
NORMALIZED_LEVEL_FIELDS = ["source_file","source_row_index","snapshot_id","event_id","market_index","market_id","market_type",
                           "market_status","runner_index","runner_id","runner_name","runner_status","side","level_index","price","size"]


def pin(path, expected):
    if not re.fullmatch(r"[a-f0-9]{64}",expected):
        raise ValueError("invalid expected sha256")
    with open(path,"rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=expected:
            raise ValueError("input pin mismatch")


def normalized_label(v):
    return " ".join(v.casefold().split()) if isinstance(v,str) else ""


def semantic_runner(market, runner, home, away):
    name = normalized_label(runner)
    if market in SELECTIONS:
        return SELECTIONS[market].get(name)
    h,a=map(normalized_label,(home,away))
    if market!="MATCH_ODDS" or not h or not a or h==a or {h,a}&{"the draw","draw"}:
        return None
    return {h:"HOME",a:"AWAY","the draw":"DRAW","draw":"DRAW"}.get(name)


def levels(payload):
    """Key every explicitly given level; absence is never turned into a quote."""
    raw = json.loads(payload) if payload else {}
    for mi,m in enumerate(raw.get("markets",[])):
        if m["type"] not in MARKETS:
            continue
        for ri,r in enumerate(m.get("runners",[])):
            for side in ("back","lay"):
                for ix,l in enumerate(r.get("odds",{}).get(side,[])):
                    yield (mi,ri,side,ix), (str(m["id"]),m["type"],m["status"],str(r["id"]),
                                           r["name"],r["status"],float(l["price"]),float(l["size"]))


def frames(projection, levels_by_index):
    """Create one frame per actual archive clock except ties, which fail closed."""
    prior = None
    for row in sorted(projection,key=lambda r:r["captured_at"]):
        clock=row["captured_at"]
        if prior is not None and clock<=prior:
            raise ValueError("tied or unordered source clock")
        prior=clock
        yield clock,row,levels_by_index.get(row["source_row_index"],{})


OBSERVED_STATS = ("attacks","corners","off_target","on_target","possession_rt","xg","yellowcards")
ARCHIVED_NUMERIC = re.compile(r"(?:0|[1-9][0-9]{0,5})(?:[.][0-9]{1,6})?")
ARCHIVED_GOALS = re.compile(r"(?:0|[1-9][0-9]{0,2})")


def archived_mapping(text):
    def pairs(xs):
        result={}
        for k,v in xs:
            if k in result:
                raise ValueError("ambiguous archived key")
            result[k]=v
        return result
    if type(text) is not str or len(text)>65536:
        return {}
    try:
        obj=json.loads(text,object_pairs_hook=pairs)
    except (ValueError,RecursionError):
        return {}
    return obj if type(obj) is dict else {}


def archived_details(row):
    # Codes are merely source keys. Do not infer goals across periods or
    # assign home/away to stat arrays where the archive has no side keys.
    def goals(v):
        return type(v) is str and bool(v) and bool(ARCHIVED_GOALS.fullmatch(v))
    score=archived_mapping(row["scores"])
    raw_stats=archived_mapping(row["stats"])
    periods=[{"source_period":k,"home":int(p["home"]),"away":int(p["away"])}
             for k in ("1","2") if type(p:=score.get(k)) is dict and set(p)=={"home","away"}
             and goals(p["home"]) and goals(p["away"])]
    stats=[{"name":k,"values_as_archived":pair,"side_order_attested":False}
           for k in OBSERVED_STATS if type(pair:=raw_stats.get(k)) is list and len(pair)==2
           and all(type(v) is str and ARCHIVED_NUMERIC.fullmatch(v) for v in pair)]
    return periods,stats


def numeric_level(price,size):
    return math.isfinite(price) and math.isfinite(size) and price>1 and size>0


def filtered_rows(path, columns, expression, limit):
    import pyarrow.dataset as ds
    if type(limit) is not int or limit < 1:
        raise ValueError("invalid row projection bound")
    out = []
    for batch in ds.dataset(path,format="parquet").scanner(
            columns=columns,filter=expression,use_threads=False,batch_size=min(limit,1024),
            batch_readahead=1,fragment_readahead=1).to_batches():
        if len(out)+batch.num_rows>limit:
            raise ValueError("selected projection bound exceeded")
        out.extend(batch.to_pylist())
    return out


def audit(original, snapshot, odds_path, original_sha, snapshot_sha, odds_sha, event_id,
          max_snapshots=2000, max_selected_levels=200000, private_frames=None):
    import pyarrow.parquet as pq
    import pyarrow.dataset as ds
    for path, digest in ((original,original_sha),(snapshot,snapshot_sha),(odds_path,odds_sha)):
        pin(path,digest)
    name=Path(original).name
    event_filter=ds.field("event_id")==event_id
    projection=filtered_rows(snapshot,MATCH_FIELDS+["source_file","source_row_index"],event_filter,max_snapshots)
    if not 1<=len(projection)<=max_snapshots:
        raise ValueError("event absent or exceeds selected snapshot bound")
    by_index={}
    for row in projection:
        i=row["source_row_index"]
        if (row["source_file"]!=name or type(i) is not int or i<0
                or i in by_index or not isinstance(row["captured_at"],datetime)):
            raise ValueError("unqualified snapshot provenance")
        by_index[i]=row
    original_file=pq.ParquetFile(original)
    wanted=set(by_index)
    offset=0
    for batch in original_file.iter_batches(batch_size=512,columns=MATCH_FIELDS,use_threads=False):
        for i,row in enumerate(batch.to_pylist(),offset):
            if row["event_id"]==event_id:
                if i not in wanted or any(by_index[i][k]!=row[k] for k in MATCH_FIELDS):
                    raise ValueError("original snapshot not preserved")
                wanted.remove(i)
        offset+=batch.num_rows
    if wanted:
        raise ValueError("restored snapshots not present in original")
    odds_filter=event_filter & ds.field("market_type").isin(sorted(MARKETS)) & ds.field("side").isin(["back","lay"])
    row_levels=filtered_rows(odds_path,NORMALIZED_LEVEL_FIELDS,odds_filter,max_selected_levels)
    observed=defaultdict(dict)
    for r in row_levels:
        i=r["source_row_index"]
        if r["source_file"]!=name or i not in by_index or r["snapshot_id"]!=by_index[i]["id"]:
            raise ValueError("odds row does not match its original snapshot")
        k=(r["market_index"],r["runner_index"],r["side"],r["level_index"])
        if k in observed[i]:
            raise ValueError("duplicate odds level")
        observed[i][k]=tuple(r[k] for k in ("market_id","market_type","market_status","runner_id",
                                            "runner_name","runner_status","price","size"))
    stats={m:Counter() for m in sorted(MARKETS)}
    max_gap=0.0
    clock_gaps=Counter()
    status_codes=Counter()
    prev=None
    origin=None
    emitted=[]
    archived_period_frames=0
    archived_stats_frames=0
    for ordinal,(clock,row,levels_seen) in enumerate(frames(projection,observed)):
        if origin is None:
            origin=clock
        raw=dict(levels(row["bf_odds"]))
        if raw!=levels_seen:
            raise ValueError("selected normalized level differs from original")
        if prev is not None:
            gap=(clock-prev).total_seconds()
            max_gap=max(max_gap,gap)
            clock_gaps["over_60s" if gap>60 else "at_most_60s"]+=1
        prev=clock
        status_codes[row["time_status"]]+=1
        book=defaultdict(lambda:defaultdict(set))
        market_ids=defaultdict(set)
        records=defaultdict(list)
        for (_,_,side,ix),(market_id,market,status,runner_id,runner,status_runner,price,size) in levels_seen.items():
            stats[market]["source_normalized_level_matches"]+=1
            if status!="OPEN" or status_runner!="ACTIVE" or not numeric_level(price,size):
                continue
            market_ids[market].add(market_id)
            label=semantic_runner(market,runner,row["home_name"],row["away_name"])
            if not label:
                stats[market]["unmapped_open_active_levels"]+=1
                continue
            book[market][(label,runner_id)].add(side)
            if private_frames is not None:
                records[market].append(dict(market=market,selection=label,side=side,level_ordinal=ix,
                                            price=str(price),size_raw=str(size)))
        for market, fields in book.items():
            if len(market_ids[market])!=1 or len(fields)!=len({label for label,_ in fields}):
                stats[market]["ambiguous_market_frames"]+=1
                records.pop(market,None)
                continue
            stats[market]["frames_with_open_mapped_levels"]+=1
            if {k[0] for k,v in fields.items() if "back" in v}==LABELS[market]:
                stats[market]["back_complete_frames"]+=1
            if {k[0] for k,v in fields.items() if "lay" in v}==LABELS[market]:
                stats[market]["lay_complete_frames"]+=1
            if {k[0] for k,v in fields.items() if v=={"back","lay"}}==LABELS[market]:
                stats[market]["two_side_complete_frames"]+=1
        periods,detail_stats=archived_details(row)
        archived_period_frames+=bool(periods)
        archived_stats_frames+=bool(detail_stats)
        if private_frames is not None:
            elapsed=clock-origin
            emitted.append({"ordinal":ordinal,"elapsed_us":(elapsed.days*86400+elapsed.seconds)*1000000+elapsed.microseconds,
                            "capture_as_archived":clock.isoformat(timespec="microseconds"),
                            "source_timer_raw":row["timer_tm"],"observed_score_periods":periods,
                            "observed_stats":detail_stats,"levels":[r for m in sorted(records) for r in sorted(
                                records[m],key=lambda r:(r["selection"],r["side"],r["level_ordinal"]))]})
    if private_frames is not None:
        payload={"schema":"e59.private-archived-frames.v1","clock_status":"SOURCE_LOCAL_UNATTESTED",
                 "interpolation":False,"source_sha256":original_sha,"snapshot_sha256":snapshot_sha,
                 "odds_sha256":odds_sha,"frames":emitted}
        write_private(private_frames,payload)
    return {"scope":"ONE_ARCHIVED_EVENT_REPLAY_PROJECTION_ONLY","archive":"LIVE",
            "source_sha256":original_sha,"snapshot_sha256":snapshot_sha,"odds_sha256":odds_sha,
            "source_normalized_snapshot_matches":len(projection),"selected_snapshot_fields":MATCH_FIELDS,
            "distinct_archived_frames":len(projection),"frames_with_named_period_scores":archived_period_frames,
            "frames_with_bounded_archived_stats":archived_stats_frames,"clock_gaps":dict(clock_gaps),"max_recorded_delta_seconds":max_gap,
            "opaque_source_status_codes":dict(status_codes),"market_coverage":{k:dict(v) for k,v in stats.items()},
            "source_clock_timezone_attested":False,"input_availability_before_cutoff_attested":False,
            "configured_cadence_attested":False,"feed_completeness_attested":False,
            "size_currency_and_fill_semantics_attested":False,"prediction_generated":False,
            "settlement_verified":False,"execution_or_trading":False}


def write_private(path,payload):
    # The operator selects an already private directory. Do not follow a symlink
    # or overwrite files; the visible CLI output remains an aggregate.
    with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"w",encoding="utf-8") as f:
        json.dump(payload,f,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())


def main():
    p=ArgumentParser(description=__doc__)
    for a in ("original","snapshot","odds"):
        p.add_argument(a)
        p.add_argument("--"+a+"-sha256",required=True)
    p.add_argument("--event-id",required=True,type=int,help="private archive event selector")
    p.add_argument("--private-frames",type=Path,help="new file inside an owner-only QA directory")
    a=p.parse_args()
    start=time.monotonic()
    try:
        r=audit(a.original,a.snapshot,a.odds,a.original_sha256,a.snapshot_sha256,a.odds_sha256,a.event_id,private_frames=a.private_frames)
    except (ValueError,OSError,KeyError,TypeError):
        p.exit(2,"projection unavailable or failed source-parity checks\n")
    r["seconds"]=time.monotonic()-start
    print(json.dumps(r,sort_keys=True,allow_nan=False))

if __name__=="__main__":
    main()
