"""Foreground service loop for a separately admitted archive cycle."""
import os
from pathlib import Path
import re
import signal
import time

from . import worker
from .archive_day_cycle import _check_private
from .state import Stop, lock, read, require, save

_TERMINAL = {"COMPLETE","HOLD_UNCONFIRMED","BLOCKED","RETRY_EXHAUSTED"}
_STATES = _TERMINAL | {"READY","RUNNING","PROGRESS","WAIT_TRANSIENT","STOPPED"}
_SAFE_READ_RETRY = {"DRIVE_TIMEOUT","DRIVE_TRANSPORT"}
_STATE_FILE = "archive-service-state.json"


def run_service(*, workspace, service_pin, step, recover_only,
                stopping=lambda:False, sleep=time.sleep, clock=time.time, max_retries=5):
    """Advance only on a verified append. After uncertain writes, only observe."""
    root=Path(workspace)
    _check_private(root)
    require(type(service_pin) is str and re.fullmatch(r"[a-f0-9]{64}",service_pin)
            and type(max_retries) is int and 0 <= max_retries <= 10,
            "ARCHIVE_SERVICE_PIN")
    path=root/_STATE_FILE
    paused=root/"ARCHIVE_SERVICE_PAUSE"

    with lock(root/"archive-service.lock"):
        require(not path.is_symlink() and (not path.exists() or path.is_file()),
                "ARCHIVE_SERVICE_STATE_UNSAFE")
        prior=read(path) if path.exists() else {"service_pin":service_pin,"state":"READY","consecutive_retries":0}
        require(type(prior) is dict and prior.get("service_pin")==service_pin
                and prior.get("state") in _STATES and type(prior.get("consecutive_retries")) is int
                and 0 <= prior["consecutive_retries"] <= max_retries,
                "ARCHIVE_SERVICE_STATE_REBIND")
        if prior["state"] in _TERMINAL:
            return prior["state"]
        retries=prior["consecutive_retries"]

        def update(state, reason=None):
            value={"service_pin":service_pin,"state":state,"pid":os.getpid(),
                   "consecutive_retries":retries,"time":clock()}
            if reason:
                value["reason"]=reason
            save(path,value)
            return state

        def pause_requested():
            return stopping() or paused.is_symlink() or paused.exists()

        while not pause_requested():
            update("RUNNING")
            try:
                result=step()
            except Stop as exc:
                if pause_requested() or exc.code=="STOP_REQUESTED":
                    return update("STOPPED")
                if exc.code=="CAS_OUTCOME_UNKNOWN":
                    try:
                        result=recover_only()
                    except Stop as observation:
                        return update("HOLD_UNCONFIRMED", observation.code)
                    if result not in {"APPEND_OBSERVED","APPEND_HOLD_ABSENT","APPEND_HOLD_DIVERGED"}:
                        return update("HOLD_UNCONFIRMED","INVALID_CAS_OBSERVATION")
                elif exc.transient and exc.code in _SAFE_READ_RETRY:
                    if retries >= max_retries:
                        return update("RETRY_EXHAUSTED",exc.code)
                    retries+=1
                    update("WAIT_TRANSIENT",exc.code)
                    for _ in range(min(60,2**retries)):
                        if pause_requested():
                            break
                        sleep(1)
                    continue
                else:
                    return update("BLOCKED",exc.code)
            if result=="ARCHIVE_COMPLETE":
                return update("COMPLETE")
            if result=="APPEND_OBSERVED":
                retries=0
                update("PROGRESS")
                continue
            if result in {"APPEND_HOLD_ABSENT","APPEND_HOLD_DIVERGED"}:
                return update("HOLD_UNCONFIRMED",result)
            return update("BLOCKED","UNRECOGNIZED_CYCLE_RESULT")
        return update("STOPPED")


def run_foreground(**kwargs):
    stop=False
    def request_stop(signum, frame):
        nonlocal stop
        stop=True
        worker.stop_handler(signum,frame)
    old_term=signal.signal(signal.SIGTERM,request_stop)
    old_int=signal.signal(signal.SIGINT,request_stop)
    try:
        worker.stopped=False
        return run_service(**kwargs,stopping=lambda:stop)
    finally:
        signal.signal(signal.SIGTERM,old_term)
        signal.signal(signal.SIGINT,old_int)
        worker.stopped=False
