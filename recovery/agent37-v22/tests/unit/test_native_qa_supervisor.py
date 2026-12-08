import signal

import pytest

from agent37_v2.native_qa_supervisor import AUTHORIZATION, STATE, SUSPENDED, run_loop
from agent37_v2.state import Stop, read, save


@pytest.fixture
def ready(tmp_path):
    cfg = tmp_path / "qa.json"
    save(cfg, {"transport": "drive-v3", "drive_folder": "qa", "originals_folder": "original"})
    save(tmp_path / AUTHORIZATION, {"drive_folder": "qa", "scope": "QA_ONLY"})
    return tmp_path, cfg


def test_native_qa_blocks_missing_authorization_and_same_destination(ready):
    root, cfg = ready
    def forbidden(*args):
        pytest.fail("worker unexpectedly received control")
    (root / AUTHORIZATION).unlink()
    with pytest.raises(Stop):
        run_loop(root, cfg, forbidden)
    save(root / AUTHORIZATION, {"drive_folder": "qa", "scope": "QA_ONLY"})
    save(cfg, {"transport": "drive-v3", "drive_folder": "qa", "originals_folder": "qa"})
    with pytest.raises(Stop, match="QA_DESTINATION_NOT_ISOLATED"):
        run_loop(root, cfg, forbidden)


def test_native_qa_relaunch_debits_attempt_and_does_not_repeat_completed(ready):
    root, cfg = ready
    def crash(*args):
        assert read(root / STATE)["attempts"] == 1
        raise RuntimeError("test process interruption")
    with pytest.raises(RuntimeError):
        run_loop(root, cfg, crash)
    outcomes = iter([75, -signal.SIGKILL, 0])
    def worker(*args):
        return next(outcomes)
    assert run_loop(root, cfg, worker, sleep=lambda _: None) == 0
    assert read(root / STATE)["attempts"] == 4
    assert run_loop(root, cfg, worker) == 0


def test_native_qa_suspend_and_fail_closed(ready):
    root, cfg = ready
    (root / SUSPENDED).touch()
    def forbidden(*args):
        pytest.fail("worker unexpectedly received control")
    assert run_loop(root, cfg, forbidden) == 0
    assert read(root / STATE)["attempts"] == 0
    (root / SUSPENDED).unlink()
    assert run_loop(root, cfg, lambda *_: 2) == 2
    assert run_loop(root, cfg, forbidden) == 2
    assert read(root / STATE)["attempts"] == 1


def test_native_qa_credential_dest_binding_cannot_change_mid_resume(ready):
    root, cfg = ready
    assert run_loop(root, cfg, lambda *_: None) == 0
    updated = read(cfg)
    updated["drive_oauth_file"] = "different-config-path"
    save(cfg, updated)
    with pytest.raises(Stop, match="QA_SUPERVISOR_STATE_MISMATCH"):
        run_loop(root, cfg, lambda *_: 0)
