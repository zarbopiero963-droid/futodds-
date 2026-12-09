"""Audit precisely why normalized HT goal pairs are null, without exposing scores."""
import argparse
from collections import Counter
import csv
from hashlib import file_digest
import io
import json
from pathlib import Path
import re
from time import perf_counter
import zipfile

import pyarrow.dataset as ds

KEYS = ("source_member", "source_row_num")
PROJECT = (*KEYS, "ht_score", "ht_home_goals", "ht_away_goals", "status")
HYPHEN = re.compile(r"\s*\d+\s*-\s*\d+\s*")


def sha(path):
    with open(path, "rb") as f:
        return file_digest(f,"sha256").hexdigest()


def independent_pair(raw):
    """Single ASCII hyphen, two complete decimal nonnegative tokens."""
    left, separator, right = raw.partition("-")
    a,b = left.strip(),right.strip()
    if separator and a.isdecimal() and b.isdecimal():
        return int(a),int(b)
    return None


def category(raw):
    if raw == "":
        return "ORIGINAL_EMPTY"
    if not raw.strip():
        return "ORIGINAL_WHITESPACE_ONLY"
    if raw.strip() == "-":
        return "ORIGINAL_DASH_SENTINEL"
    if independent_pair(raw) is not None:
        return "ORIGINAL_CANONICAL_PARSEABLE"
    if re.fullmatch(r"\s*\d+\s*[xX×:]\s*\d+\s*",raw):
        return "ORIGINAL_ALTERNATE_SEPARATOR_CANDIDATE"
    if re.fullmatch(r"\s*(?:\d+\s*-|-\s*\d+)\s*",raw):
        return "ORIGINAL_SINGLE_TOKEN_OR_SIGN"
    if raw.count("-") > 1:
        return "ORIGINAL_MULTIPLE_DASHES"
    return "ORIGINAL_OTHER_MALFORMED"


def source_rows(path, manifest):
    if path.stat().st_size != manifest["source_zip_bytes"] or sha(path) != manifest["source_zip_sha256"]:
        raise ValueError("CSV ZIP pin mismatch")
    out = {}
    with zipfile.ZipFile(path) as z:
        for member in z.infolist():
            if member.is_dir():
                continue
            name = Path(member.filename).name
            if name in out:
                raise ValueError("duplicate CSV member")
            with z.open(member) as f:
                reader = csv.reader(io.TextIOWrapper(f,encoding="utf-8-sig",newline=""),strict=True)
                header = next(reader)
                if len(set(header)) != len(header) or "ht_score" not in header:
                    raise ValueError("HT source field missing or ambiguous")
                source_col=header.index("ht_score")
                values=[]
                for row in reader:
                    if len(row) != len(header):
                        raise ValueError("CSV row width differs")
                    values.append(row[source_col])
                out[name]=values
    expected_names = {f"futodds_games_{date}.csv" for date in manifest["dates"]["filename_dates"]}
    if set(out)!=expected_names or len(out)!=manifest["members"] or sum(map(len,out.values()))!=manifest["rows"]:
        raise ValueError("daily CSV coverage differs from manifest")
    return out


def audit(pl10, pin, raw_folder):
    start=perf_counter()
    if sha(pl10)!=pin:
        raise ValueError("PL10 pin mismatch")
    normalized=ds.dataset(pl10,format="parquet")
    root=Path(raw_folder)
    totals, finished, months, inputs = Counter(), Counter(), [], set()
    for path in sorted((root/"manifest").glob("manifest_*.json")):
        m=json.loads(path.read_text(encoding="utf-8"))
        name=m["source_zip"]
        if name != "futodds_games_"+m["month"]+".zip" or name in inputs:
            raise ValueError("unexpected archive mapping")
        inputs.add(name)
        raw=source_rows(root/"zip"/name,m)
        seen,c=set(),Counter()
        for block in normalized.to_batches(columns=list(PROJECT),filter=(ds.field("source_zip")==name),
                                           batch_size=1024,batch_readahead=1,use_threads=False):
            for r in block.to_pylist():
                key=(r["source_member"],r["source_row_num"])
                day, index=key
                if key in seen or day not in raw or type(index) is not int or not 1<=index<=len(raw[day]):
                    raise ValueError("invalid or duplicate provenance key")
                seen.add(key)
                value=raw[day][index-1]
                kind=category(value)
                c[kind]+=1
                if r["status"]=="FT":
                    finished[kind]+=1
                if r["ht_score"] != (value if value!="" else None):
                    c["RAW_HT_PROJECTION_MISMATCH"]+=1
                expected=independent_pair(value)
                if (expected is not None) != bool(HYPHEN.fullmatch(value)):
                    c["INDEPENDENT_VS_DECLARED_GRAMMAR_MISMATCH"]+=1
                a,b=r["ht_home_goals"],r["ht_away_goals"]
                if a is None and b is None:
                    c["NORMALIZED_BOTH_NULL"]+=1
                if (a is None)!=(b is None):
                    c["NORMALIZED_ONE_SIDED_NULL"]+=1
                if expected is not None and (a,b)!=expected:
                    c["PARSEABLE_LOST_OR_CHANGED"]+=1
                if expected is None and (a,b)!=(None,None):
                    c["UNPARSEABLE_WITH_DERIVED_VALUE"]+=1
        if len(seen)!=m["rows"]:
            raise ValueError("source HT rows absent from normalized archive")
        c["MATCHED_ROWS"]=len(seen)
        totals.update(c)
        months.append({"month":m["month"],"source_zip_sha256":m["source_zip_sha256"],"counts":dict(c)})
    if len(months)!=25 or totals["MATCHED_ROWS"]!=normalized.count_rows() or sha(pl10)!=pin:
        raise ValueError("incomplete or changed source inventory")
    for key in ("RAW_HT_PROJECTION_MISMATCH","INDEPENDENT_VS_DECLARED_GRAMMAR_MISMATCH",
                "NORMALIZED_ONE_SIDED_NULL","PARSEABLE_LOST_OR_CHANGED","UNPARSEABLE_WITH_DERIVED_VALUE"):
        totals.setdefault(key,0)
    return {"scope":"RAW_CSV_HT_SCORE_TO_PINNED_PL10_ONLY", "pl10_sha256":pin,
            "elapsed_seconds":round(perf_counter()-start,3), "counts":dict(totals),
            "normalized_null_cells":totals["NORMALIZED_BOTH_NULL"]*2+totals["NORMALIZED_ONE_SIDED_NULL"],
            "counts_for_normalized_ft_status":dict(finished),"months":months,
            "provider_format_attested":False,"repair_applied":False,"raw_values_emitted":False}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pl10");p.add_argument("pin");p.add_argument("raw_folder");p.add_argument("output")
    a=p.parse_args()
    report=audit(a.pl10,a.pin,a.raw_folder)
    with open(a.output,"x",encoding="utf-8") as f:json.dump(report,f,indent=2,sort_keys=True)
    print(json.dumps({k:v for k,v in report.items() if k!="months"},sort_keys=True))
