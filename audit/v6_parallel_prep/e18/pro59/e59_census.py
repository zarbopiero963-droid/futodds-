"""Read-only local census of explicitly pinned LIVE product pairs."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
import itertools
import json
from pathlib import Path
import re
import time

DIGEST = re.compile(r"[0-9a-f]{64}")
POLICY = {
    "reconciled": False,
    "promotion": "NEEDS_EXPLICIT_SHARED_NAMESPACE_AND_AUTHENTIC_IDENTITY_BRIDGE",
    "diagnostics_only": "Numeric intersections do not prove namespaces or fixture identity.",
    "clock": "SOURCE_CAPTURE_CLOCK_ROLE_AND_TIMEZONE_NOT_ATTESTED",
    "pit": "NOT_ESTABLISHED",
    "availability": "ROOT_PAYLOAD_OBSERVED_NOT_MARKET_DEPTH_OR_FEED_COMPLETENESS",
}


def pinned(row):
    p=Path(row["path"])
    h=row["sha256"]
    if not DIGEST.fullmatch(h):
        raise ValueError("invalid pinned digest")
    with p.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=h:
            raise ValueError("pin mismatch")
    return p


def numeric_key(value):
    if type(value) is int and value>0:
        return value
    if type(value) is str and re.fullmatch(r"[1-9][0-9]{0,18}",value):
        return int(value)
    return None


def payload_class(value):
    if value is None:
        return "null"
    if not value or not value.strip():
        return "blank"
    try:
        obj=json.loads(value)
    except (ValueError,RecursionError):
        return "invalid_json"
    if not isinstance(obj,dict):
        return "not_object"
    return "nonempty_object" if obj else "empty_object"


def scan(cfg):
    import pyarrow.parquet as pq
    start=time.monotonic()
    universe={}
    by_day=[]
    rows=0
    day_counts=Counter()
    plpath=pinned(cfg["prematch"])
    pl10=pq.ParquetFile(plpath)
    prematch_bf=Counter()
    for b in pl10.iter_batches(columns=["id_betfair"],use_threads=False,batch_size=8192):
        for v in b.column(0).to_pylist():
            k=numeric_key(v)
            if k is not None:
                prematch_bf[k]+=1
    matches_in_research=[]
    for entry in cfg["days"]:
        source=pq.ParquetFile(pinned(entry["source"]))
        mirrors=[pq.ParquetFile(pinned(part)) for part in entry["mirrors"]]
        expected=source.metadata.num_rows
        if sum(m.metadata.num_rows for m in mirrors)!=expected:
            raise ValueError("metadata row counts differ")
        fields=["id","event_id","captured_at","home_name","away_name","league_name","league_cc","bf_odds","opta_data","scores","stats"]
        def observations(fs, cols):
            for f in fs:
                for rb in f.iter_batches(columns=cols,use_threads=False,batch_size=512):
                    yield from rb.to_pylist()
        clocks=defaultdict(list)
        rowcount=0
        any_book=set()
        concentrations=Counter()
        for i,pair in enumerate(itertools.zip_longest(observations([source],fields),
                observations(mirrors,fields+["source_file","source_row_index"]))):
            src,restored=pair
            if (src is None or restored is None or restored["source_row_index"]!=i
                    or restored["source_file"]!=entry["source_name"] or any(src[k]!=restored[k] for k in fields)):
                raise ValueError("snapshot provenance or selected-field mismatch")
            rowcount+=1
            id_=numeric_key(src["event_id"])
            if id_ is None:
                concentrations["missing_live_event_id_rows"]+=1
                continue
            node=universe.setdefault(id_,{"identity":set(),"nested_ids":set(),"days":set()})
            node["identity"].add((src["home_name"],src["away_name"],src["league_name"],src["league_cc"]))
            node["days"].add(entry["source_name"])
            if isinstance(src["captured_at"],datetime):
                clocks[id_].append(src["captured_at"])
            else:
                concentrations["missing_capture_clock_rows"]+=1
            for field in ("scores","opta_data","stats"):
                concentrations[f"{field}:{payload_class(src[field])}"]+=1
            odds=src["bf_odds"]
            k=payload_class(odds)
            concentrations[f"bf_odds:{k}"]+=1
            if k=="nonempty_object":
                any_book.add(id_)
                nested_key=numeric_key(json.loads(odds).get("event_id"))
                if nested_key:
                    node["nested_ids"].add(nested_key)
        if rowcount!=expected:
            raise ValueError("read rows differ from expected")
        by_day.append({"day":entry["source_name"].removesuffix(".parquet"),
                       "sources_pinned":1,"mirror_parts_pinned":len(mirrors),"rows":rowcount,
                       "verified_mirror_fields":len(fields),"distinct_live_keys_with_capture":len(clocks),
                       "live_keys_with_nonempty_odds_root":len(any_book),
                       "duplicate_capture_observations":sum(len(v)-len(set(v)) for v in clocks.values()),
                       "payload_counts":dict(concentrations)})
        rows+=rowcount
    nodes_with_bf=sum(bool(n["nested_ids"]) for n in universe.values())
    nested_identity_names=defaultdict(set)
    for k,node in universe.items():
        for id_ in node["nested_ids"]:
            nested_identity_names[id_].add(k)
    multi_live=set(k for k,node in universe.items() if len(node["nested_ids"])>1)
    multi_bf=set(k for k,associated in nested_identity_names.items() if len(associated)>1)
    return {"scope":"LOCAL_PINNED_LIVE_ONLY", "policy":POLICY, "capture_rows":rows,"archives":len(by_day),
            "days":by_day,"global_distinct_live_event_ids":len(universe),
            "live_ids_seen_multiple_days":sum(len(n["days"])>1 for n in universe.values()),
            "live_ids_with_conflicting_identity_text":sum(len(n["identity"])>1 for n in universe.values()),
            "live_ids_with_nested_book_event":nodes_with_bf,
            "live_ids_with_multiple_nested_book_event_values":len(multi_live),
            "nested_book_event_ids_with_multiple_live_ids":len(multi_bf),
            "raw_live_key_numeric_overlap_with_pl10_betfair_id":len(set(universe).intersection(prematch_bf)),
            "nested_book_key_numeric_overlap_with_pl10_betfair_id":len(set(nested_identity_names).intersection(prematch_bf)),
            "nested_book_keys_in_both_with_one_row_one_live_id":sum(
                prematch_bf[id_]==1 and len(nested_identity_names[id_])==1
                and not (nested_identity_names[id_]&multi_live)
                for id_ in set(nested_identity_names).intersection(prematch_bf)),
            "pl10_rows":pl10.metadata.num_rows,"pl10_rows_positive_betfair_id":sum(prematch_bf.values()),
            "pl10_distinct_positive_betfair_ids":len(prematch_bf),
            "reconciliations_admitted":0,"elapsed_s":time.monotonic()-start}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("private_pinned_inventory")
    a=p.parse_args()
    try:
        report=scan(json.loads(Path(a.private_pinned_inventory).read_bytes()))
    except (ValueError,KeyError,OSError,TypeError):
        p.exit(2,"census rejected: missing or mismatched private inputs\n")
    print(json.dumps(report,sort_keys=True,allow_nan=False))

if __name__=="__main__":
    main()
