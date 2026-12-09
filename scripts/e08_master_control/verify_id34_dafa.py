"""Reexecute exact E08 ID34 HT/FT verifier on dafa0e9 blob pins."""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import sys

REF = "dafa0e9779cfc3d8b93591f7d8ac54b972986190"
TREE = "f5141489ebd97bc489badc38838a4811ce3507ea"
DATA = "220cacece6a590d0b39e01d222a892aad09b71dba462dcbf7fb9127d1b88ebea"
PINS = {
    "src/futodds/science/timing.py": "16d5d7abe8287e0e6b9fab41fddeb3301d743cba",
    "src/futodds/science/count_models.py": "c60a3a537446e0989149d57aebbbe3c42674fa62",
    "src/futodds/science/batch2_common.py": "66293ba133a8a1343440b284234739344a05e5d1",
    "src/futodds/science/markets.py": "e5f6f996ad58b28f60569bbd86b1b8330c2bd59c",
    "src/futodds/science/scoring.py": "ab7a9bc70aa2dcc4062764b88e47628a94fc985c",
    "src/futodds/science/distributions.py": "37ce451b21b5f593bb35c0bcd134ecb5f27717d8",
    "src/futodds/science/data/catalog_511.json": "e5c7f1c888e44f0aa2fd42d01a66ba025bea17a1",
    "src/futodds/science/markets_extended.py": "4b903bf9c5ec8597ce01b6354e5c613074ccb4a6",
    "src/futodds/science/validation_ext.py": "10ce43fd9db1c59c2517fc03a5f6e75a685fdd02",
    "src/futodds/science/indicators_lab.py": "c2e4f70ea66425425c955305afec8be49c4a7f9b",
    "docs/v6-prematch-evidence/formulas/TIMING_E08_024_035.md": "6fb17fae44b449f3b6d039c35cbf7173d92d82a9",
    "docs/science/formulas/34.json": "78a22c61cedd82219be3916e311cefb24d1ee041",
    "tests/scientific/test_e08_id34_paired_periods.py": "9bc1350bbe15dc64ca7f4c03270dfdde89e56167",
    "scripts/e08_master_control/e08_id34_period_ratio.py": "d7d41fb813338aa7dffb703bfa11e30c16ea3d11",
    "scripts/e08_master_control/e08_id20_all_cohorts.py": "370c2e82939d3aa1ef587964a2f72cc68cbb62de",
    "scripts/e08_master_control/e08_id20_empirical_totals.py": "6ec46395fdf0642bb4d4a90658f40ffe0b929eeb"
}

def git_blob(path):
    b = path.read_bytes()
    return hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--parquet", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    source = args.source.resolve()
    observed = {path: git_blob(source/path) for path in PINS}
    if observed != PINS:
        raise RuntimeError("immutable source pins differ")
    sys.path[0:0] = [str(source/"src"), str(source/"scripts/e08_master_control")]
    old = importlib.import_module("e08_id34_period_ratio")
    if Path(old.__file__).resolve() != source/"scripts/e08_master_control/e08_id34_period_ratio.py":
        raise RuntimeError("unexpected verifier origin")
    # Keep pinned verifier intact; rerun the same schema/admission/comparison.
    old.base.CANDIDATE = REF
    old.base.TREE = TREE
    old.base.BLOBS = {k: PINS[f"src/futodds/science/{k}.py"] for k in old.base.BLOBS}
    old.TIMING_BLOB = PINS["src/futodds/science/timing.py"]
    old.SPEC_BLOB = PINS["docs/v6-prematch-evidence/formulas/TIMING_E08_024_035.md"]
    # Add explicit runtime metadata (not read backward from output).
    core_check = old._check_exact_code
    def recheck():
        return {**core_check(), **observed}
    old._check_exact_code = recheck
    report = old.audit(args.parquet, DATA, args.receipt)
    report["verifier_repin_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    report["runtime_pin_kind"] = "Official per-file Git blobs on stated ref"
    report["full_tree_locally_materialized"] = False
    report["tree_pin_provenance"] = "Official GitHub tree value supplied by repository coordinator; selected files verified individually"
    print(json.dumps(report, sort_keys=True, indent=2))
    return report["status"] != "PASS"


if __name__ == "__main__":
    raise SystemExit(main())
