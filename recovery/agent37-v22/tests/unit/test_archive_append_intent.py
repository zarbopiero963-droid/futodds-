from __future__ import annotations

import pytest

from agent37_v2.archive_append_intent import ArchiveAppendIntent
from agent37_v2.drive_v2_cas import PinnedRecordCAS, Snapshot
from agent37_v2.state import Stop


class CASMemory(PinnedRecordCAS):
    def __init__(self, case):
        self.case = case
        self.original = Snapshot("one", '"etag1"', b"before")
        self.state = self.original
        self.sends = 0

    def snapshot(self):
        return self.state

    def replace(self, expected, candidate):
        assert self.state == expected
        self.sends += 1
        if self.case != "lost_not_sent":
            self.state = Snapshot("one", '"etag2"', candidate)
        if self.case.startswith("lost"):
            raise Stop("CAS_OUTCOME_UNKNOWN")


@pytest.mark.parametrize("case,observation", [
    ("normal","APPEND_OBSERVED"),
    ("lost_sent","APPEND_OBSERVED"),
    ("lost_not_sent","APPEND_HOLD_ABSENT"),
])
def test_one_write_with_durable_recovery(tmp_path,case,observation):
    tmp_path.chmod(0o700)
    cas = CASMemory(case)
    path=tmp_path/"pending.json"
    first=ArchiveAppendIntent(path,cas)
    if case=="normal":
        assert first.commit_one(cas.original,b"after")==observation
    else:
        with pytest.raises(Stop,match="CAS_OUTCOME_UNKNOWN"):
            first.commit_one(cas.original,b"after")
    reopened=ArchiveAppendIntent(path,cas)
    assert reopened.recover()==observation
    assert reopened.commit_one(cas.original,b"after")==observation
    assert cas.sends==1


def test_rebind_and_rollback_refused(tmp_path):
    tmp_path.chmod(0o700)
    cas=CASMemory("normal")
    intent=ArchiveAppendIntent(tmp_path/"pending.json",cas)
    assert intent.commit_one(cas.original,b"after")=="APPEND_OBSERVED"
    with pytest.raises(Stop,match="ARCHIVE_INTENT_REBIND"):
        intent.commit_one(cas.original,b"different")
    cas.state=cas.original
    with pytest.raises(Stop,match="ARCHIVE_INTENT_REMOTE_ROLLBACK"):
        intent.recover()
    assert cas.sends==1


def test_reopen_after_write_but_before_observation(tmp_path):
    tmp_path.chmod(0o700)
    cas=CASMemory("lost_sent")
    path=tmp_path/"pending.json"
    first=ArchiveAppendIntent(path,cas)
    with pytest.raises(Stop,match="CAS_OUTCOME_UNKNOWN"):
        first.commit_one(cas.original,b"after")
    reopened=ArchiveAppendIntent(path,cas)
    # A caller now sees the appended record and the planner gives a no-op.
    assert reopened.commit_one(cas.state,cas.state.body)=="APPEND_OBSERVED"
    assert '"OBSERVED"' in path.read_text()
    assert cas.sends==1


def test_recover_divergence_does_not_send(tmp_path):
    tmp_path.chmod(0o700)
    cas=CASMemory("lost_not_sent")
    intent=ArchiveAppendIntent(tmp_path/"pending.json",cas)
    with pytest.raises(Stop,match="CAS_OUTCOME_UNKNOWN"):
        intent.commit_one(cas.original,b"after")
    cas.state=Snapshot("one",'"etag3"',b"competing writer")
    assert intent.recover()=="APPEND_HOLD_DIVERGED"
    assert cas.sends==1


def test_late_legacy_guard_decline_never_writes_or_journals_intent(tmp_path):
    tmp_path.chmod(0o700)
    cas = CASMemory("normal")
    path = tmp_path / "pending.json"
    intent = ArchiveAppendIntent(path,cas)
    def stop():
        raise Stop("HANDOFF_LEGACY_VERSION_DRIFT")
    with pytest.raises(Stop, match="HANDOFF_LEGACY_VERSION_DRIFT"):
        intent.commit_one(cas.original,b"after",before_replace=stop)
    assert cas.sends == 0 and not path.exists()
