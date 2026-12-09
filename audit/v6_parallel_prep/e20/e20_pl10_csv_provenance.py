"""Private original CSV -> PL10 normalized provenance audit, no writes to input."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import csv
from hashlib import file_digest
import io
import json
from pathlib import Path
import re
from time import perf_counter
import zipfile

import pyarrow as pa
import pyarrow.dataset as ds

KEYS = ("source_zip", "source_member", "source_row_num")
ALIASES = {"odds_over_25": "odds_over_2.5", "odds_under_25": "odds_under_2.5",
           "prob_over_25": "prob_over_2.5", "prob_under_25": "prob_under_2.5",
           "prob_over_05_ht": "prob_over_0.5_ht", "vendor_home_games_used": "home_games_used",
           "vendor_away_games_used": "away_games_used",
           "vendor_home_gf_avg": "home_goals_scored_ft_avg",
           "vendor_away_gf_avg": "away_goals_scored_ft_avg", "date_raw": "date"}
DERIVED = {"kickoff": ("date",), "ht_home_goals": ("ht_score",), "ht_away_goals": ("ht_score",),
           "is_tbc": ("home", "away")}
HT = re.compile(r"^\s*(\d+)\s*-\s*(\d+)\s*$")
DAY = re.compile(r"futodds_games_(\d{4}-\d{2}-\d{2})\.csv")
MISMATCH = {"source_nonempty_norm_null", "source_column_absent_norm_present",
            "source_empty_norm_present", "value_difference_or_undeclared_transform",
            "nonempty_unparsed_unclassified"}


def sha(path):
    with open(path, "rb") as f:
        return file_digest(f, "sha256").hexdigest()


def read_source(path, manifest):
    if (path.name != manifest["source_zip"] or path.stat().st_size != manifest["source_zip_bytes"]
            or sha(path) != manifest["source_zip_sha256"]):
        raise ValueError("CSV ZIP pin mismatch")
    members = {}
    with zipfile.ZipFile(path) as archive:
        for i in archive.infolist():
            if i.is_dir():
                continue
            name = Path(i.filename).name
            match = DAY.fullmatch(name)
            if name in members or not match or not match[1].startswith(manifest["month"]):
                raise ValueError("duplicate or unknown source member")
            with archive.open(i) as raw:
                reader = csv.reader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""),
                                    strict=True)
                header = next(reader)
                index = {x: j for j, x in enumerate(header)}
                if len(index) != len(header):
                    raise ValueError("duplicate header columns")
                rows = list(reader)
                if any(len(r) != len(header) for r in rows):
                    raise ValueError("source row width mismatch")
                members[name] = (index, rows)
    if (len(members) != manifest["members"] or
            sum(len(rows) for _, rows in members.values()) != manifest["rows"] or
            sorted(DAY.fullmatch(name)[1] for name in members) !=
            sorted(manifest["dates"]["filename_dates"])):
        raise ValueError("manifest source coverage mismatch")
    return members


def convert(t):
    if pa.types.is_string(t) or pa.types.is_large_string(t):
        return str
    if pa.types.is_boolean(t):
        return {"yes": True, "no": False, "true": True, "false": False}.__getitem__
    if pa.types.is_integer(t):
        return int
    if pa.types.is_floating(t):
        return float
    return None


def classify(raw, present, out, parser):
    if not present:
        return "source_column_absent_norm_null" if out is None else "source_column_absent_norm_present"
    if raw == "":
        return "source_empty_norm_null" if out is None else "source_empty_norm_present"
    if out is None:
        return "source_nonempty_norm_null"
    if parser is None:
        return "nonempty_unparsed_unclassified"
    try:
        same = parser(raw) == out
    except (ValueError, KeyError, TypeError, OverflowError):
        return "nonempty_unparsed_unclassified"
    return "semantic_equal" if same else "value_difference_or_undeclared_transform"


def _derived(name, hr, row, out):
    if any(field not in hr for field in DERIVED[name]):
        return ("declared_transform_expected_null" if out is None
                else "value_difference_or_undeclared_transform")
    r = [row[hr[k]] for k in DERIVED[name]]
    if name == "is_tbc":
        expected = any(x.strip().upper() == "TBC" for x in r)
    elif name == "kickoff":
        expected = datetime.fromisoformat(r[0])
        if expected.utcoffset() is None:
            return "nonempty_unparsed_unclassified"
    else:
        match = HT.fullmatch(r[0])
        expected = int(match[1 if name == "ht_home_goals" else 2]) if match else None
    if expected != out:
        return "value_difference_or_undeclared_transform"
    return ("declared_transform_expected_null" if expected is None else "declared_transform_equal")


def audit(path, pin, raw_root, months=None, *, batch_size=1024, progress=None):
    if sha(path) != pin:
        raise ValueError("PL10 pin mismatch")
    start = perf_counter()
    d = ds.dataset(path, format="parquet")
    source_root = Path(raw_root)
    manifests = sorted((source_root/"manifest").glob("manifest_*.json"))
    if months is None and len(manifests) != 25:
        raise ValueError("full comparison needs 25 manifests")
    all_counts = defaultdict(Counter)
    details = []
    observed_headers = set()
    seen_archives = set()
    for path_m in manifests:
        manifest = json.loads(path_m.read_text(encoding="utf-8"))
        month = manifest["month"]
        if months is not None and month not in months:
            continue
        name = manifest["source_zip"]
        if name != f"futodds_games_{month}.zip" or name in seen_archives:
            raise ValueError("unexpected archive mapping")
        seen_archives.add(name)
        src = read_source(source_root/"zip"/name, manifest)
        for header, _ in src.values():
            observed_headers.update(header)
        compare = set().union(*(header.keys() for header, _ in src.values()))
        seen, row_flags, acc = set(), Counter(), defaultdict(Counter)
        matched = unmatched = duplicates = 0
        parsers = {f.name: convert(f.type) for f in d.schema}
        for b in d.to_batches(filter=(ds.field("source_zip") == name),
                              batch_size=batch_size, batch_readahead=1, use_threads=False):
            names = b.schema.names
            src_member = b.column(names.index("source_member")).to_pylist()
            ordinals = b.column(names.index("source_row_num")).to_pylist()
            pairs = []
            for j, (mem,num) in enumerate(zip(src_member, ordinals)):
                if mem not in src or type(num) is not int or not 1 <= num <= len(src[mem][1]):
                    unmatched += 1
                    continue
                if (mem,num) in seen:
                    duplicates += 1
                    continue
                seen.add((mem,num))
                h, rs = src[mem]
                pairs.append((j, h, rs[num-1]))
            matched += len(pairs)
            marked = defaultdict(set)
            for f, column in zip(b.schema, b.columns):
                field = f.name
                if field in KEYS:
                    continue
                raw_field = ALIASES.get(field,field)
                values = column.to_pylist()
                counts = acc[field]
                if field not in DERIVED and raw_field not in compare:
                    # Raw field absent for this entire archive, generated fields
                    # stay out of any source-payload inference.
                    if field in GLOBAL_DERIVED:
                        counts["derived_or_metadata_norm_null"] += sum(values[j] is None for j,_,_ in pairs)
                        counts["derived_or_metadata_norm_present"] += sum(values[j] is not None for j,_,_ in pairs)
                        continue
                pcounter = parsers[field]
                for j, h, r in pairs:
                    if field in DERIVED:
                        try:
                            code = _derived(field,h,r,values[j])
                        except (ValueError, OverflowError):
                            code = "nonempty_unparsed_unclassified"
                    else:
                        p = h.get(raw_field)
                        code = classify(r[p] if p is not None else "",p is not None,values[j],pcounter)
                    counts[code] += 1
                    if code in MISMATCH:
                        marked[code].add(j)
            for code, myrows in marked.items():
                row_flags[code] += len(myrows)
        observed = {k:sum(f[k] for f in acc.values()) for k in set().union(*(set(f) for f in acc.values()))}
        for key, counts in acc.items():
            all_counts[key].update(counts)
        details.append({"month": month, "matched_rows": matched, "normalized_unmatched": unmatched,
                        "normalized_duplicate_rows": duplicates, "source_rows_unmatched": manifest["rows"] - matched,
                        "fields_total": observed, "rows_by_mismatch": dict(row_flags),
                        "source_zip_sha256": manifest["source_zip_sha256"]})
        if progress is not None:
            progress(details[-1])
    if not details or (months is not None and {x["month"] for x in details} != set(months)):
        raise ValueError("requested months not covered")
    missing_archive_rows = (d.count_rows() - sum(x["matched_rows"] + x["normalized_unmatched"] +
                                                x["normalized_duplicate_rows"] for x in details)
                            if months is None else None)
    if sha(path) != pin:
        raise ValueError("PL10 changed during comparison")
    return {"scope":"RAW_CSV_TO_NORMALIZED_PL10", "source_candidates": len(details), "pl10_sha256":pin,
            "elapsed_seconds":round(perf_counter()-start,3), "parts":details,
            "normalized_rows_outside_archive_inventory":missing_archive_rows,
            "field_counts":{k: dict(v) for k,v in sorted(all_counts.items())},
            "source_headers_without_same_name_pl10_column":sorted(observed_headers - set(d.schema.names)),
            "declared_aliases":ALIASES,"declared_derived_checks":DERIVED,
            "no_raw_values_emitted":True,"normalization_loss_certified":False,"pit_certified":False}


GLOBAL_DERIVED = frozenset(("source_month","source_file_date","match_entity_id","entity_confidence",
                            "entity_class","calendar_date","home_key","away_key","match_key","row_id",
                            "is_primary","is_duplicate_row","is_history_eligible","is_eval_eligible"))


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pl10"); p.add_argument("pin"); p.add_argument("csv_root")
    p.add_argument("--month",action="append")
    p.add_argument("--output",required=True)
    a=p.parse_args()
    report=audit(a.pl10, a.pin, a.csv_root, a.month,
                 progress=lambda m: print(json.dumps(m,sort_keys=True),flush=True))
    with open(a.output,"x",encoding="utf-8") as f:
        json.dump(report,f,indent=2,sort_keys=True)
        f.write("\n")
