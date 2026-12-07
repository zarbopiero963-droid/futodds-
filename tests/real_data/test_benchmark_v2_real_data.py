"""REAL_DATA fail-closed checks for Benchmark V2 (GATE 5)."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

pytestmark = pytest.mark.real_data

def mandatory_inputs(outputs_dir: Path, warehouse_dir: Path) -> dict[str, Path]:
    """Resolve the same required artifacts on an isolated Linux runner."""
    return {
        "matches_prepared": outputs_dir / "matches_prepared.parquet",
        "matches_compact": outputs_dir / "matches_compact.parquet",
        "anomalies": warehouse_dir / "anomalies" / "csv_anomaly_reconciliation.parquet",
        "benchmark_v1": outputs_dir / "benchmark_walkforward_v1.json",
    }


MANDATORY = mandatory_inputs(
    Path(os.environ.get("FUTODDS_SCIENCE_OUTPUTS", "/workspace/futodds/science_bench/outputs")),
    Path(os.environ.get("FUTODDS_PL9_OUTPUT", "/workspace/futodds/dw_build/output")),
)

# V2 artifacts (required once the laboratory has been executed).
def _first_existing(*candidates: Path) -> Path:
    for path in candidates:
        if path.is_file() and path.stat().st_size > 0:
            return path
    return candidates[0]


_REPO_DOCS = Path(__file__).resolve().parents[2] / "docs"
_V2_OUT = Path("/workspace/futodds/science_bench_v2/outputs")
V2_MANDATORY_AFTER_RUN = {
    "benchmark_v2_json": _first_existing(_REPO_DOCS / "benchmark_walkforward_v2.json", _V2_OUT / "benchmark_walkforward_v2.json"),
    "benchmark_v2_txt": _first_existing(_REPO_DOCS / "benchmark_walkforward_v2_report.txt", _V2_OUT / "benchmark_walkforward_v2_report.txt"),
    "comparison": _first_existing(_REPO_DOCS / "benchmark_v1_v2_comparison.json", _V2_OUT / "benchmark_v1_v2_comparison.json"),
    "sha256": _first_existing(_REPO_DOCS / "pl13_drive_sha256_manifest.json", _V2_OUT / "benchmark_v2_sha256_manifest.json"),
}

OVERRIDE = os.environ.get("FUTODDS_V2_MANDATORY_DIR")


def _strict() -> bool:
    return os.environ.get("FUTODDS_STRICT_DATA", "").strip() in {"1", "true", "TRUE", "yes"} or (
        os.environ.get("FUTODDS_CERT_MODE", "").upper() in {"FULL", "REAL_DATA", "STRICT"}
    )


def _require(paths: dict[str, Path], *, label: str) -> dict[str, Path]:
    missing = [name for name, path in paths.items() if not path.is_file() or path.stat().st_size <= 0]
    if missing:
        msg = f"FUTODDS Benchmark V2 {label}: mandatory dataset(s) missing or empty: {missing}"
        if _strict():
            pytest.fail(msg)
        pytest.skip(msg)
    return paths


def test_mandatory_inputs_fail_closed_when_absent():
    # Allow a unit-level demonstration of fail-closed behaviour via override dir.
    if OVERRIDE:
        paths = {k: Path(OVERRIDE) / v.name for k, v in MANDATORY.items()}
    else:
        paths = dict(MANDATORY)
    _require(paths, label="inputs")


def test_certified_sample_and_canonical_ids_on_real_rows():
    _require(MANDATORY, label="inputs")
    import pandas as pd
    from futodds.identity.canonical_entities import make_league_id
    from futodds.reconcile.certified_sample import prepare_certified_frame

    matches = pd.read_parquet(MANDATORY["matches_prepared"])
    anomalies = pd.read_parquet(MANDATORY["anomalies"])
    # Use a one-month slice plus all collisions for speed, still real rows.
    sample = matches
    out, report = prepare_certified_frame(sample, anomalies=anomalies)
    assert report["rows_deleted"] == 0
    assert report["original_rows_retained"] == len(matches)
    assert report["rows_excluded_unresolved_or_conflict"] >= 0
    assert int(out["is_certified_eval"].sum()) <= int(out["is_certified_primary"].sum())
    # 1,903 (country, competition) pairs, 1,591 names
    pairs = out.groupby(["country", "competition"], dropna=False).ngroups
    names = out["competition"].nunique(dropna=False)
    assert pairs == 1903
    assert names == 1591
    assert out["league_id"].nunique() == pairs
    # Homonymous Premier League (if present) must have distinct IDs
    pl = out[out["competition"] == "Premier League"]
    if pl["country"].nunique() > 1:
        ids = {make_league_id(c, "Premier League") for c in pl["country"].unique()}
        assert len(ids) == pl["country"].nunique()
    # No certified row may lack league_id / team_id
    cert = out[out["is_certified_eval"]]
    assert cert["league_id"].ne("").all()
    assert cert["team_id_home"].ne("").all()
    assert cert["team_id_away"].ne("").all()


def test_v2_artifacts_fail_closed_after_run_or_when_strict():
    # If the laboratory has not been run yet, STRICT mode fails (fail-closed);
    # otherwise the test skips only when not in certification mode.
    require_v2 = os.environ.get("FUTODDS_REQUIRE_V2_ARTIFACTS", "1").strip() not in {"0", "false", "no"}
    if require_v2 or _strict():
        _require(V2_MANDATORY_AFTER_RUN, label="outputs")
        import json
        payload = json.loads(V2_MANDATORY_AFTER_RUN["benchmark_v2_json"].read_text(encoding="utf-8"))
        assert payload.get("superiority_over_futodds_claimed") is False
        assert payload.get("futodds_probabilities_temporal_status") == "TEMPORAL_STATUS_UNVERIFIED_CAVEAT"
        assert payload.get("benchmark_v1_status") == "SUPERSEDED_HISTORICAL"
        assert (payload.get("availability") or {}).get("verified_claim") is False
        # Monthly Over 0.5 HT must not reproduce the V1 9.6492 bug
        stab = (
            (payload.get("markets_oos_full") or {})
            .get("over_0_5_ht", {})
            .get("stability_full_valid", {})
        )
        for model, st in stab.items():
            mean = st.get("log_loss_monthly_mean")
            if mean is not None:
                assert float(mean) < 2.0, f"{model} monthly HT log-loss still looks like the V1 bug: {mean}"
    else:
        pytest.skip("V2 artifacts not required in this invocation")
