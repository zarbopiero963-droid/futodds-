"""FAST: an idempotent re-run skips unchanged stages."""

from __future__ import annotations

from futodds.orchestrator.dag import STAGE_ORDER
from futodds.orchestrator.runner import run_pipeline


def test_second_run_skips_every_completed_unchanged_stage(seeded_env):
    first = run_pipeline(seeded_env)
    assert first.success, first.error
    assert [s.action for s in first.stages] == ["ran"] * len(STAGE_ORDER)
    second = run_pipeline(seeded_env, resume=True)
    assert second.success, second.error
    assert [s.action for s in second.stages] == ["skipped"] * len(STAGE_ORDER)
    assert {s.reason for s in second.stages} == {"unchanged_inputs_and_verified_outputs"}


def test_changed_remote_file_invalidates_sync_and_downstream(seeded_env):
    first = run_pipeline(seeded_env)
    assert first.success, first.error
    # Mutate a remote artefact; only sync-drive (and anything depending on
    # incoming) must re-run. We just assert sync-drive is not skipped.
    (seeded_env.mirror_root / "upcoming_matches.json").write_text(
        '[{"match_id": "lab-2", "lambda_home": 1.1, "lambda_away": 1.6}]\n',
        encoding="utf-8",
    )
    second = run_pipeline(seeded_env, resume=True)
    assert second.success, second.error
    by_name = {s.stage: s for s in second.stages}
    assert by_name["sync-drive"].action == "ran"
