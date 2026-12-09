"""Private archive quote-depth census; no clock, fill, or liquidity attestation."""
import argparse
from   collections import Counter, defaultdict
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import re
import time

HEX=re.compile(r"[0-9a-f]{64}")
FIELDS=["source_row_index","source_file","id","event_id","captured_at","bf_odds"]
NORMALIZED=["source_file","source_row_index","snapshot_id","event_id","market_index","market_id","market_type","market_status","market_total_matched","runner_index","runner_id","runner_status","runner_total_matched","last_price_traded","side","level_index","price","size"]


def pin(path,h):
    if not HEX.fullmatch(h):
        raise ValueError("invalid digest")
    with Path(path).open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=h:
            raise ValueError("digest differs")


def number(v, *, present=True):
    if not present:
        return "missing_key",None
    if v is None:
        return "null",None
    if type(v) not in (int,float,str) or isinstance(v,str) and not v.strip():
        return "invalid",None
    try:
        x=float(v)
    except (ValueError,TypeError,OverflowError):
        return "invalid",None
    if not math.isfinite(x):
        return "nonfinite",None
    return ("positive" if x>0 else "negative" if x<0 else "zero"),x


def classify_book(levels):
    count=Counter()
    valid=set()
    for level in levels:
        if not isinstance(level,dict):
            count["malformed_level"]+=1
            continue
        category,size=number(level.get("size"),present="size" in level)
        count[f"size_{category}"]+=1
        price_category,price=number(level.get("price"),present="price" in level)
        count[f"price_{price_category}"]+=1
        if category=="positive" and price is not None and price>1:
            count["positive_valid_levels"]+=1
            valid.add(price)
    count["books_nonempty"]+=bool(levels)
    count["books_multiple_raw_levels"]+=len(levels)>1
    count["books_multiple_distinct_positive_price_levels"]+=len(valid)>1
    return count


def scan(original,snap,odds,original_sha,snap_sha,odds_sha,event,max_frames=500,max_levels=100000):
    import pyarrow.parquet as pq
    import pyarrow.dataset as ds
    for p,h in ((original,original_sha),(snap,snap_sha),(odds,odds_sha)):
        pin(p,h)
    day=Path(original).name
    def selective(path,columns,limit):
        out=[]
        for rb in ds.dataset(path,format="parquet").scanner(
                filter=ds.field("event_id")==event,columns=columns,use_threads=False,batch_size=1024,
                batch_readahead=1,fragment_readahead=1).to_batches():
            if len(out)+rb.num_rows>limit:
                raise ValueError("selected projection exceeds bound")
            out.extend(rb.to_pylist())
        return out
    snapshots=selective(snap,FIELDS,max_frames)
    if not snapshots:
        raise ValueError("no snapshots")
    indexed={s["source_row_index"]:s for s in snapshots}
    if len(indexed)!=len(snapshots):
        raise ValueError("duplicate snapshot source ordinal")
    outstanding=set(indexed)
    offset=0
    file=pq.ParquetFile(original)
    for batch in file.iter_batches(batch_size=512,columns=FIELDS[2:],use_threads=False):
        for i,row in enumerate(batch.to_pylist(),offset):
            if row["event_id"]==event:
                if i not in outstanding or indexed[i]["source_file"]!=day or any(indexed[i][f]!=row[f] for f in FIELDS[2:]):
                    raise ValueError("snapshot projection differs from original")
                outstanding.remove(i)
        offset+=batch.num_rows
    if outstanding:
        raise ValueError("unmatched restored snapshots")
    normalized=selective(odds,NORMALIZED,max_levels)
    norm={}
    for r in normalized:
        if (r["source_file"]!=day or r["source_row_index"] not in indexed
                or r["snapshot_id"]!=indexed[r["source_row_index"]]["id"]):
            raise ValueError("normalized level has no matching source row")
        if r["side"] not in ("back","lay"):
            continue # warehouse placeholders for empty sides are not quote levels
        key=(r["source_row_index"],r["market_index"],r["runner_index"],r["side"],r["level_index"])
        fingerprint=tuple(r[k] for k in ("market_id","market_type","market_status","market_total_matched",
                                         "runner_id","runner_status","runner_total_matched","last_price_traded","price","size"))
        if key in norm:
            raise ValueError("duplicate normalized slot")
        norm[key]=fingerprint
    market_counts=Counter()
    book_updates=Counter()
    side_counts=defaultdict(Counter)
    matches=0
    root_payloads=0
    market_count=0
    fill_like=set()
    capture_times=[]
    for row in snapshots:
        if isinstance(row["captured_at"],datetime):
            capture_times.append(row["captured_at"])
        data=json.loads(row["bf_odds"]) if row["bf_odds"] else {}
        observed_markets=data.get("markets",[])
        if data:
            root_payloads+=1
            x=data.get("last_updated")
            book_updates["missing" if "last_updated" not in data else "null" if x is None else type(x).__name__]+=1
        for mi,m in enumerate(observed_markets):
            market_count+=1
            mtype=m["type"]
            status=m.get("status")
            market_counts[str(status)]+=1
            market_counts["with_market_total_matched_key"]+=("total_matched" in m)
            for ri,r in enumerate(m.get("runners",[])):
                market_counts["runner_observations"]+=1
                market_counts["runner_total_matched_key"]+=("total_matched" in r)
                market_counts["runner_last_price_traded_key"]+=("last_price_traded" in r)
                fill_like.update(k for k in r.keys() if any(token in k.lower() for token in ("execution","fill","order_id")))
                pair=r.get("odds",{})
                for side in ("back","lay"):
                    books=side_counts[(mtype,side)]
                    books["open_active_runner_side_slots"]+=(status=="OPEN" and r.get("status")=="ACTIVE")
                    books["side_slots"]+=1
                    ll=pair.get(side)
                    books["side_key_absent"]+=side not in pair
                    books["side_null"]+=side in pair and ll is None
                    if ll is None: ll=[]
                    if not isinstance(ll,list):
                        raise ValueError("unrecognized level representation")
                    books["raw_levels"]+=len(ll)
                    depth=classify_book(ll)
                    books.update(depth)
                    if status=="OPEN" and r.get("status")=="ACTIVE":
                        books["open_active_books_multiple_distinct_positive_price_levels"]+=depth["books_multiple_distinct_positive_price_levels"]
                    for ix,l in enumerate(ll):
                        if not isinstance(l,dict):
                            raise ValueError("unrecognized level payload")
                        key=(row["source_row_index"],mi,ri,side,ix)
                        expected=(str(m["id"]),mtype,status,number(m.get("total_matched"))[1],
                                  str(r["id"]),r.get("status"),number(r.get("total_matched"))[1],
                                  number(r.get("last_price_traded"))[1],number(l.get("price"))[1],number(l.get("size"))[1])
                        if norm.pop(key,None)!=expected:
                            raise ValueError("raw normalized book parity differs")
                        matches+=1
    if norm:
        raise ValueError("extra normalized side level slots")
    sides={}
    for (m,side), c in sorted(side_counts.items()):
        sides.setdefault(m,{})[side]=dict(c)
    return {"scope":"ONE_HISTORICAL_ARCHIVED_EVENT_NONREPRESENTATIVE",
            "source_sha256":original_sha,"snapshot_sha256":snap_sha,"odds_sha256":odds_sha,
            "snapshots":len(snapshots),"capture_clock_present":len(capture_times),"distinct_capture_clocks":len(set(capture_times)),
            "snapshots_with_odds_root_payload":root_payloads,"odds_root_last_updated_by_type":dict(book_updates),
            "market_observations":market_count,"market_observed_metadata":dict(market_counts),
            "levels_verified_original_normalized":matches,"nested_book_depth":sides,
            "runner_field_names_matching_order_or_fill_search":sorted(fill_like),
            "order_id_or_executed_fill_proven":False,"clock_role_timezone_and_cutoff_proven":False,
            "volume_currency_and_units_proven":False,"execution_possible_or_guaranteed":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for input_ in ("original","snapshot","odds"):
        p.add_argument(input_)
        p.add_argument("--"+input_+"-sha256",required=True)
    p.add_argument("--event-id",type=int,required=True)
    a=p.parse_args()
    clock=time.monotonic()
    try:
        result=scan(a.original,a.snapshot,a.odds,a.original_sha256,a.snapshot_sha256,a.odds_sha256,a.event_id)
    except (KeyError,ValueError,TypeError,OSError) as exc:
        p.exit(2,"archive depth census rejected\n")
    result["seconds"]=time.monotonic()-clock
    print(json.dumps(result,sort_keys=True,allow_nan=False))

if __name__=="__main__":
    main()
