import sqlite3

import pytest

from futodds.warehouse.result_recovery import ResultRecoveryJournal, ResultRecoveryPlan


def _plan(*days):
    return ResultRecoveryPlan("a" * 64, "b" * 64, days)


def test_plan_only_selects_current_archive_gaps():
    inventory = {
        "source_date_inventory_sha256": "a" * 64,
        "source_zip_manifest_sha256": "b" * 64,
        "missing_source_file_dates_in_observed_span": ["2026-10-12", "2026-09-11", "2026-10-11"],
    }
    plan = ResultRecoveryPlan.from_verified_inventory(inventory)
    assert plan.days == ("2026-10-11", "2026-10-12")
    assert plan.sha256 == _plan("2026-10-11", "2026-10-12").sha256
    assert plan.sha256 != ResultRecoveryPlan("c" * 64, "b" * 64, plan.days).sha256
    assert plan.sha256 != ResultRecoveryPlan("a" * 64, "c" * 64, plan.days).sha256


@pytest.mark.parametrize("days", [
    ("2026-11-27",), ("2026-10-11", "2026-10-11"), ("2026-10-12", "2026-10-11"),
])
def test_reject_plan_scope_order_and_duplicate(days):
    with pytest.raises(ValueError):
        _plan(*days)


def test_restart_refuses_replay_then_resumes_after_matching_receipt(tmp_path):
    plan = _plan("2026-10-11", "2026-10-12")
    path = tmp_path / "qa checkpoint.sqlite"
    journal = ResultRecoveryJournal(path, plan)
    with pytest.raises(sqlite3.OperationalError):
        journal.begin_next()
    journal.initialize()
    assert journal.begin_next() == "2026-10-11"
    restarted = ResultRecoveryJournal(path, plan)
    restarted.initialize()
    assert restarted.status() == {"2026-10-11": "INTENT", "2026-10-12": "NOT_RUN"}
    with pytest.raises(RuntimeError, match="replay"):
        restarted.begin_next()
    with pytest.raises(ValueError):
        restarted.record_verified_receipt("2026-10-12", "f" * 64)
    restarted.record_verified_receipt("2026-10-11", "f" * 64)
    restarted.record_verified_receipt("2026-10-11", "f" * 64)
    with pytest.raises(ValueError):
        restarted.record_verified_receipt("2026-10-11", "e" * 64)
    assert restarted.begin_next() == "2026-10-12"
    restarted.record_verified_receipt("2026-10-12", "e" * 64)
    assert restarted.begin_next() is None


def test_checkpoint_rejects_different_plan_or_noncontiguous_days(tmp_path):
    path = tmp_path / "checkpoint.sqlite"
    journal = ResultRecoveryJournal(path, _plan("2026-10-11", "2026-10-12"))
    journal.initialize()
    with pytest.raises(ValueError, match="authorized source plan"):
        ResultRecoveryJournal(path, _plan("2026-10-12")).initialize()
    with sqlite3.connect(path) as db:
        db.execute("INSERT INTO attempts VALUES ('2026-10-12', 'INTENT', NULL)")
    with pytest.raises(ValueError, match="contiguous"):
        journal.begin_next()


def test_concurrent_local_admission_allows_exactly_one_intent(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    path = tmp_path / "checkpoint.sqlite"
    plan = _plan("2026-10-11", "2026-10-12")
    ResultRecoveryJournal(path, plan).initialize()

    def try_begin():
        try:
            return ResultRecoveryJournal(path, plan).begin_next()
        except RuntimeError as err:
            assert "ambiguous" in str(err)
            return "BLOCKED"

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: try_begin(), range(2)))
    assert sorted(results) == ["2026-10-11", "BLOCKED"]
