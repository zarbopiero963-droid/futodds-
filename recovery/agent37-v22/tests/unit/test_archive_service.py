from collections import deque
from pathlib import Path

import pytest

from agent37_v2.archive_service import run_service
from agent37_v2.state import Stop,read


@pytest.fixture
def case(tmp_path):
    tmp_path.chmod(0o700)
    calls=[]
    q=deque()
    def step():
        calls.append("step")
        value=q.popleft()
        if isinstance(value,Exception):
            raise value
        return value
    def observe():
        calls.append("observe")
        return "APPEND_HOLD_ABSENT"
    args=dict(workspace=tmp_path,service_pin="a"*64,step=step,recover_only=observe,
              sleep=lambda _:None,clock=lambda:1)
    return args,q,calls


def test_only_verified_append_moves_forward(case):
    args,q,calls=case
    q.extend(["APPEND_OBSERVED","APPEND_OBSERVED","ARCHIVE_COMPLETE"])
    assert run_service(**args)=="COMPLETE" and len(calls)==3
    assert run_service(**args)=="COMPLETE" and len(calls)==3


def test_unknown_send_only_observes_and_pauses(case):
    args,q,calls=case
    q.append(Stop("CAS_OUTCOME_UNKNOWN"))
    assert run_service(**args)=="HOLD_UNCONFIRMED"
    assert run_service(**args)=="HOLD_UNCONFIRMED" and calls==["step","observe"]


def test_read_transient_bounded_and_write_not_retried(case):
    args,q,calls=case
    q.extend([Stop("DRIVE_TIMEOUT",True),Stop("DRIVE_UPLOAD_TIMEOUT",True)])
    assert run_service(**args)=="BLOCKED" and len(calls)==2
    state=read(Path(args["workspace"])/"archive-service-state.json")
    assert state["reason"]=="DRIVE_UPLOAD_TIMEOUT" and state["consecutive_retries"]==1


def test_durable_cap_and_binding(case):
    args,q,calls=case
    q.extend([Stop("DRIVE_TIMEOUT",True),Stop("DRIVE_TIMEOUT",True)])
    args["max_retries"]=1
    assert run_service(**args)=="RETRY_EXHAUSTED" and len(calls)==2
    with pytest.raises(Stop,match="ARCHIVE_SERVICE_STATE_REBIND"):
        run_service(**{**args,"service_pin":"b"*64})


def test_stop_marker_and_resumption(case):
    args,q,calls=case
    marker=Path(args["workspace"])/"ARCHIVE_SERVICE_PAUSE"
    marker.touch()
    assert run_service(**args)=="STOPPED" and not calls
    marker.unlink()
    q.append("ARCHIVE_COMPLETE")
    assert run_service(**args)=="COMPLETE" and len(calls)==1
