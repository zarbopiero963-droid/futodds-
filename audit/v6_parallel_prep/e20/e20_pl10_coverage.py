"""Private, read-only coverage audit of normalized PL10 Parquet values."""
import argparse
from collections import Counter
import json
from hashlib import file_digest
import re
from time import perf_counter

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

# Explicit rules only. A suspicious value remains in the source unchanged.
# Decimal odds zero is separately counted even though flagged by this rule.
ODDS = frozenset(("odds_ft_home", "odds_ft_draw", "odds_ft_away",
                  "odds_ht_home", "odds_ht_draw", "odds_ht_away"))
NONNEG_INT = frozenset(("home_goals", "away_goals", "ht_home_goals", "ht_away_goals",
                       "corners_home", "corners_away", "yellow_cards_home",
                       "yellow_cards_away", "red_cards_home", "red_cards_away"))
# A sample established these named 1X2 fields are percentages in PL10.
PERCENT = frozenset(("prob_home_win", "prob_draw", "prob_away"))
FIELDS = ("null", "nan", "infinite", "zero", "blank_text", "domain_anomaly")


def _false(n):
    return pa.repeat(False, n)


def _valid(mask):
    return pc.fill_null(mask, False)


def _size(mask):
    return pc.sum(mask).as_py() or 0


def _rule(name, values, n):
    t = values.type
    numeric = pa.types.is_integer(t) or pa.types.is_floating(t) or pa.types.is_decimal(t)
    if not numeric or name not in ODDS | NONNEG_INT | PERCENT:
        return _false(n)
    if name in ODDS:
        mask = pc.less_equal(values, 1)
    else:
        mask = pc.less(values, 0)
        if name in PERCENT:
            mask = pc.or_(mask, pc.greater(values, 100))
    if pa.types.is_floating(t):
        mask = pc.and_(mask, pc.is_finite(values))
    return _valid(mask)


def scan_batches(batches, schema):
    """Distinguish nulls, non-finite numerics, zero and named field rules."""
    if len(set(schema.names)) != len(schema.names):
        raise ValueError("duplicate columns")
    stats = [{"name": f.name, "type": str(f.type), **dict.fromkeys(FIELDS, 0)}
             for f in schema]
    cross = Counter()
    rows = 0
    for b in batches:
        if not b.schema.equals(schema):
            raise ValueError("batch schema mismatch")
        n = b.num_rows
        rows += n
        presence = {name: _false(n) for name in FIELDS}
        for f, v, result in zip(schema, b.columns, stats):
            t = f.type
            null = pc.is_null(v)
            masks = {"null": null, "domain_anomaly": _rule(f.name, v, n)}
            if pa.types.is_floating(t):
                masks.update(nan=_valid(pc.is_nan(v)), infinite=_valid(pc.is_inf(v)))
            if pa.types.is_floating(t) or pa.types.is_integer(t) or pa.types.is_decimal(t):
                masks["zero"] = _valid(pc.equal(v, 0))
            if pa.types.is_string(t) or pa.types.is_large_string(t):
                masks["blank_text"] = _valid(pc.equal(pc.utf8_trim_whitespace(v), ""))
            for key, mask in masks.items():
                result[key] += _size(mask)
                presence[key] = pc.or_(presence[key], mask)
        for key, mask in presence.items():
            cross[key] += _size(mask)
        concern = _false(n)
        for key in FIELDS:
            if key != "zero":
                concern = pc.or_(concern, presence[key])
        cross["any_nonzero_category"] += _size(concern)

    totals = {key: sum(f[key] for f in stats) for key in FIELDS}
    return {"scope": "NORMALIZED_PREMATCH_ONLY", "rows": rows, "columns": len(schema),
            "field_totals": totals, "rows_by_category": dict(cross),
            "fields": stats, "origin": "UNCLASSIFIED_ORIGINAL_NOT_COMPARED",
            "original_lossless_comparison": "NOT_RUN",
            "checks": {"decimal_odds_gt_one": sorted(ODDS),
                       "nonnegative_counts": sorted(NONNEG_INT),
                       "percentage_0_to_100": sorted(PERCENT)}}


def scan(path, expected_sha256, *, batch_size=1024):
    if (type(expected_sha256) is not str or re.fullmatch(r"[a-f0-9]{64}", expected_sha256) is None
            or type(batch_size) is not int or not 1 <= batch_size <= 4096):
        raise ValueError("expected exact SHA-256 and bounded batch size")
    t0 = perf_counter()
    with open(path, "rb") as f:
        observed = file_digest(f, "sha256").hexdigest()
        if observed != expected_sha256:
            raise ValueError("PL10 candidate SHA-256 mismatch")
        f.seek(0)
        p = pq.ParquetFile(f)
        result = scan_batches(p.iter_batches(batch_size=batch_size, use_threads=False),
                              p.schema_arrow)
        if result["rows"] != p.metadata.num_rows:
            raise ValueError("incomplete scan")
        f.seek(0)
        if file_digest(f, "sha256").hexdigest() != observed:
            raise ValueError("PL10 candidate changed during audit")
    return {**result, "source_sha256": observed,
            "elapsed_seconds": round(perf_counter()-t0, 3), "batch_size": batch_size}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet")
    parser.add_argument("--expected-sha256", required=True)
    arg = parser.parse_args()
    print(json.dumps(scan(arg.parquet, arg.expected_sha256), sort_keys=True))
