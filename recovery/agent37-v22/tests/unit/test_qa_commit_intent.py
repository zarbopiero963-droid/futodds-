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
