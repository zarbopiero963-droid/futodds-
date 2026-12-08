import os
from pathlib import Path
import subprocess
import sys

import pytest

from agent37_v2.qa_commit_intent import QACommitIntent
from agent37_v2.state import Stop
from test_master_clone_tx import CloneDrive, candidate, INVENTORY, TITLE


def test_response_lost_after_commit_only_observation_after_reopen(tmp_path):
    f=CloneDrive()
    tx=f.clone()
    tx.fence(expected_epoch=0,new_writer="first")
    ledger=QACommitIntent(tmp_path/"local.sqlite",tx)
    f.timeout=True
    with pytest.raises(Stop,match="CAS_OUTCOME_UNKNOWN"):
        ledger.stage_once(epoch=1,writer="first",**candidate())
    ledger.close()
    tx.close()
    f.timeout=False
    tx=f.clone()
    ledger=QACommitIntent(tmp_path/"local.sqlite",tx)
    assert ledger.stage_once(epoch=1,writer="first",**candidate())=="OBSERVED_QA_ONLY"
    assert f.writes==2
    ledger.close()
    tx.close()


def test_process_exits_after_intent_but_before_submission(tmp_path):
    path=tmp_path/"local.sqlite"
    program="""
import os,sys
from agent37_v2.qa_commit_intent import QACommitIntent
from test_master_clone_tx import CloneDrive,candidate
tx=CloneDrive().clone()
def abrupt(**kw):
    os._exit(79)
tx.stage=abrupt
QACommitIntent(sys.argv[1],tx).stage_once(epoch=1,writer='first',**candidate())
"""
    env={**os.environ,"PYTHONPATH":os.pathsep.join(map(str,[
        Path(__file__).resolve().parents[2], Path(__file__).resolve().parent
    ]))}
    result=subprocess.run([sys.executable,"-c",program,str(path)],env=env,capture_output=True,timeout=10)
    assert result.returncode==79, result.stderr.decode(errors="replace")
    f=CloneDrive()
    tx=f.clone()
    tx.fence(expected_epoch=0,new_writer="first")
    ledger=QACommitIntent(path,tx)
    assert ledger.stage_once(epoch=1,writer="first",**candidate())=="PENDING_NOT_OBSERVED"
    with pytest.raises(Stop,match="INTENT_UNRESOLVED_PRIOR"):
        ledger.stage_once(epoch=1,writer="first",**candidate(14))
    assert f.writes==1
    ledger.close()
    tx.close()


def test_rebinding_or_regressing_observed_append_refused(tmp_path):
    f=CloneDrive()
    tx=f.clone()
    tx.fence(expected_epoch=0,new_writer="first")
    original=f.body
    p=QACommitIntent(tmp_path/"local.sqlite",tx)
    assert p.stage_once(epoch=1,writer="first",**candidate())=="OBSERVED_QA_ONLY"
    changed=candidate()
    changed["receipt"]["manifest"]["drive_id"]="other-manifest"
    with pytest.raises(Stop,match="INTENT_REBIND"):
        p.stage_once(epoch=1,writer="first",**changed)
    f.body=original
    with pytest.raises(Stop,match="INTENT_REMOTE_ROLLBACK"):
        p.recover(INVENTORY[13])
    assert f.writes==2
    p.close()
    tx.close()


def test_refuse_copy_of_old_local_database_under_different_scope(tmp_path):
    f=CloneDrive()
    tx=f.clone()
    path=tmp_path/"local.sqlite"
    p=QACommitIntent(path,tx)
    p.close()
    tx.close()
    import httpx
    from test_master_clone_tx import BASE, PREV, _digest, _json
    from agent37_v2.master_clone_tx import MasterCloneTransaction
    other=MasterCloneTransaction(file_id="different",folder_id="folder123",title=TITLE,
                                 access_token=lambda:"data",baseline_sha256=_digest(BASE),inventory=INVENTORY,
                                 predecessor_sha256=_digest(_json(PREV)),transport=httpx.MockTransport(f.request))
    with pytest.raises(Stop,match="INTENT_SCOPE_MISMATCH"):
        QACommitIntent(path,other)
    other.close()


def test_uncertified_intent_never_persists(tmp_path):
    f=CloneDrive()
    tx=f.clone()
    p=QACommitIntent(tmp_path/"local.sqlite",tx)
    broken=candidate()
    broken["receipt"]["integrity"].clear()
    with pytest.raises(Stop,match="TX_UNCERTIFIED"):
        p.stage_once(epoch=1,writer="first",**broken)
    assert p.db.execute("SELECT COUNT(*) FROM record").fetchone()==(0,)
    p.close()
    tx.close()


def _leave_unsent(tx, ledger, monkeypatch):
    def interrupted(**kwargs):
        raise Stop("LOCAL_INTERRUPTION")
    with monkeypatch.context() as m:
        m.setattr(tx,"stage",interrupted)
        with pytest.raises(Stop,match="LOCAL_INTERRUPTION"):
            ledger.stage_once(epoch=1,writer="old",**candidate())


def test_retry_retires_old_fence_before_durable_new_attempt(tmp_path, monkeypatch):
    f=CloneDrive()
    tx=f.clone()
    tx.fence(expected_epoch=0,new_writer="old")
    path=tmp_path/"local.sqlite"
    ledger=QACommitIntent(path,tx)
    _leave_unsent(tx,ledger,monkeypatch)
    ledger.close()
    ledger=QACommitIntent(path,tx)
    assert ledger.recover(INVENTORY[13])=="PENDING_NOT_OBSERVED"
    original_stage=tx.stage

    def checked_stage(**kwargs):
        import sqlite3
        with sqlite3.connect(path) as observer:
            assert observer.execute("SELECT epoch, writer FROM attempt").fetchone()==(2,"new")
        with pytest.raises(Stop,match="TX_STALE_WRITER"):
            original_stage(epoch=1,writer="old",**candidate())
        return original_stage(**kwargs)

    monkeypatch.setattr(tx,"stage",checked_stage)
    assert ledger.retry_after_fence(expected_epoch=1,new_writer="new",**candidate())=="OBSERVED_QA_ONLY"
    assert ledger.retry_after_fence(expected_epoch=2,new_writer="other",**candidate())=="OBSERVED_QA_ONLY"
    assert tx.status()==(2,"new",1)
    assert f.writes==3
    ledger.close()
    tx.close()


def test_retry_if_original_append_arrived_is_read_only(tmp_path, monkeypatch):
    f=CloneDrive()
    tx=f.clone()
    tx.fence(expected_epoch=0,new_writer="old")
    ledger=QACommitIntent(tmp_path/"local.sqlite",tx)
    _leave_unsent(tx,ledger,monkeypatch)
    tx.stage(epoch=1,writer="old",**candidate())
    assert ledger.retry_after_fence(expected_epoch=1,new_writer="new",**candidate())=="OBSERVED_QA_ONLY"
    assert tx.status()==(1,"old",1)
    assert f.writes==2
    ledger.close()
    tx.close()


def test_lost_fence_response_never_dispatches_until_fresh_fence(tmp_path, monkeypatch):
    f=CloneDrive()
    tx=f.clone()
    tx.fence(expected_epoch=0,new_writer="old")
    ledger=QACommitIntent(tmp_path/"local.sqlite",tx)
    _leave_unsent(tx,ledger,monkeypatch)
    f.timeout=True
    with pytest.raises(Stop,match="CAS_OUTCOME_UNKNOWN"):
        ledger.retry_after_fence(expected_epoch=1,new_writer="new",**candidate())
    f.timeout=False
    assert tx.status()==(2,"new",0)
    assert ledger.recover(INVENTORY[13])=="PENDING_NOT_OBSERVED"
    with pytest.raises(Stop,match="TX_STALE_WRITER"):
        ledger.retry_after_fence(expected_epoch=1,new_writer="new",**candidate())
    assert ledger.retry_after_fence(expected_epoch=2,new_writer="third",**candidate())=="OBSERVED_QA_ONLY"
    assert tx.status()==(3,"third",1)
    ledger.close()
    tx.close()


def test_legacy_unbound_attempt_never_retries(tmp_path, monkeypatch):
    f=CloneDrive()
    tx=f.clone()
    tx.fence(expected_epoch=0,new_writer="old")
    ledger=QACommitIntent(tmp_path/"local.sqlite",tx)
    _leave_unsent(tx,ledger,monkeypatch)
    ledger.db.execute("DELETE FROM attempt")
    with pytest.raises(Stop,match="INTENT_LEGACY_HOLD"):
        ledger.retry_after_fence(expected_epoch=1,new_writer="new",**candidate())
    assert f.writes==1
    ledger.close()
    tx.close()


def test_old_append_wins_fence_race_no_second_dispatch(tmp_path, monkeypatch):
    f=CloneDrive()
    tx=f.clone()
    tx.fence(expected_epoch=0,new_writer="old")
    ledger=QACommitIntent(tmp_path/"local.sqlite",tx)
    _leave_unsent(tx,ledger,monkeypatch)
    replace=tx._cas.replace

    def competing_replace(snapshot, body):
        with monkeypatch.context() as m:
            m.setattr(tx._cas,"replace",replace)
            tx.stage(epoch=1,writer="old",**candidate())
        return replace(snapshot,body)

    with monkeypatch.context() as m:
        m.setattr(tx._cas,"replace",competing_replace)
        with pytest.raises(Stop,match="CAS_"):
            ledger.retry_after_fence(expected_epoch=1,new_writer="new",**candidate())
    assert ledger.recover(INVENTORY[13])=="OBSERVED_QA_ONLY"
    assert tx.status()==(1,"old",1)
    ledger.close()
    tx.close()
