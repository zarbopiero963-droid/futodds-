from __future__ import annotations

from pathlib import Path

import pytest

from agent37_v2 import archive_day_cycle as cycle
from agent37_v2.drive_v2_cas import PinnedRecordCAS, Snapshot
from agent37_v2.drive_v3 import DriveV3Reads
from agent37_v2.drive_v3_upload import DriveV3Uploads
from agent37_v2.state import Stop,canonical,save


class CASMemory(PinnedRecordCAS):
    def __init__(self):
        self.counter=13

    def snapshot(self):
        return Snapshot("one",f'"{self.counter}"',b'{"epoch":4,"writer":"approved"}')


class Reader(DriveV3Reads):
    def __init__(self):
        self.allowed={"destination"}


class Uploader(DriveV3Uploads):
    def __init__(self):
        self.folder="destination"


@pytest.fixture
def cycle_case(tmp_path, monkeypatch):
    files=[{"name":f"legacy-{i}.parquet"} for i in range(13)] + [
        {"name":"2025-09-29.parquet"}, {"name":"2025-09-30.parquet"}]
    tmp_path.chmod(0o700)
    cas=CASMemory()
    prior={"previous":"reference"}
    calls=[]
    monkeypatch.setattr(cycle,"validate_inventory",lambda *_:files)
    def inspect(*_, **__):
        return {"master_pass":cas.counter,"records":[
            {"source":row,"manifest":{"id":"manifest"}} for row in files[13:cas.counter]]}
    monkeypatch.setattr(cycle,"inspect_checkpoint",inspect)
    def worker(uploader, path, source, segment, previous, first, expected):
        calls.append(("worker",source,previous,expected))
        return {"receipt":True}
    def apply(intent, reader, **args):
        calls.append(("append",args["source"],args["previous"]))
        save(intent.path,{"pending":True})
        cas.counter+=1
        return "APPEND_OBSERVED"
    monkeypatch.setattr(cycle,"append_verified_day",apply)
    options=dict(workspace=tmp_path,cas=cas,reader=Reader(),uploader=Uploader(),
                 lease_probe=lambda *_:True,pins=dict(destination="destination",
                    predecessor_sha=cycle.digest(canonical(prior)),inventory_raw=b"x",
                    inventory_sha="a"*64,baseline_sha="b"*64),
                 segment_bytes=1000,epoch=4,writer="approved",first_previous=prior,run_worker=worker)
    return options,calls,files


def test_second_date_consumes_previous_committed_manifest(cycle_case):
    options,calls,files=cycle_case
    assert cycle.run_one_day(**options)=="APPEND_OBSERVED"
    assert cycle.run_one_day(**options)=="APPEND_OBSERVED"
    assert cycle.run_one_day(**options)=="ARCHIVE_COMPLETE"
    assert calls[0][1:]==(files[13],options["first_previous"],files[12])
    assert calls[2][1:]==(files[14],{"id":"manifest"},files[13])
    assert len(calls)==4


def test_lease_denial_never_runs_worker(cycle_case):
    options,calls,_=cycle_case
    options["lease_probe"]=lambda *_:False
    with pytest.raises(Stop,match="ARCHIVE_CYCLE_LEASE_REQUIRED"):
        cycle.run_one_day(**options)
    assert not calls and not (Path(options["workspace"])/"archive-cycle.json").exists()


def test_on_lost_reply_never_starts_another_day(cycle_case,monkeypatch):
    options,calls,_=cycle_case
    def uncertain(intent,*_,**__):
        save(intent.path,{"pending":True})
        raise Stop("CAS_OUTCOME_UNKNOWN")
    monkeypatch.setattr(cycle,"append_verified_day",uncertain)
    with pytest.raises(Stop,match="CAS_OUTCOME_UNKNOWN"):
        cycle.run_one_day(**options)
    monkeypatch.setattr(cycle.ArchiveAppendIntent,"recover",lambda _:"APPEND_HOLD_ABSENT")
    assert cycle.run_one_day(**options)=="APPEND_HOLD_ABSENT"
    assert [record[0] for record in calls]==["worker"]
    options["cas"].counter=14
    monkeypatch.setattr(cycle.ArchiveAppendIntent,"recover",lambda _:"APPEND_OBSERVED")
    assert cycle.run_one_day(**options)=="APPEND_OBSERVED"
    assert [record[0] for record in calls]==["worker"]


def test_recovery_only_has_no_worker_path(cycle_case,monkeypatch):
    options,calls,files=cycle_case
    assert cycle.run_one_day(**options,recovery_only=True)=="APPEND_HOLD_ABSENT"
    assert not calls and not (Path(options["workspace"])/"archive-cycle.json").exists()
    def before_send(*_,**__):
        raise Stop("SNAPSHOT_INCOMPLETE")
    monkeypatch.setattr(cycle,"append_verified_day",before_send)
    with pytest.raises(Stop,match="SNAPSHOT_INCOMPLETE"):
        cycle.run_one_day(**options)
    assert cycle.run_one_day(**options,recovery_only=True)=="APPEND_HOLD_ABSENT"
    assert [row[0] for row in calls]==["worker"]


def test_changed_legacy_pause_stops_day_before_append(cycle_case):
    from agent37_v2.legacy_handoff_gate import LegacyPauseGuard
    from test_legacy_handoff_gate import pair, pins
    options, calls, _ = cycle_case
    cp, lk = pair()
    state = [cp, lk]
    guard = LegacyPauseGuard(lambda: state[0], lambda: state[1], **pins(cp, lk))
    options["legacy_guard"] = guard
    def worker(*_, before_remote_publication):
        calls.append(("worker",))
        before_remote_publication()
        state[1] = Snapshot(lk.record_id, '"changed"', lk.body)
        return {"receipt": True}
    options["run_worker"] = worker
    with pytest.raises(Stop, match="HANDOFF_LEGACY_VERSION_DRIFT"):
        cycle.run_one_day(**options)
    assert calls == [("worker",)] and options["cas"].counter == 13
    assert (options["workspace"] / "archive-cycle.json").is_file()


def test_guarded_day_rechecks_active_lease_before_publication(cycle_case):
    from agent37_v2.legacy_handoff_gate import LegacyPauseGuard
    from test_legacy_handoff_gate import pair, pins
    options,calls,_ = cycle_case
    cp,lk = pair()
    options["legacy_guard"] = LegacyPauseGuard(lambda:cp,lambda:lk,**pins(cp,lk))
    enabled = True
    options["lease_probe"] = lambda *_: enabled
    def worker(*_, before_remote_publication):
        nonlocal enabled
        enabled = False
        before_remote_publication()
        calls.append(("sent",))
        return {"receipt":True}
    options["run_worker"] = worker
    with pytest.raises(Stop,match="ARCHIVE_CYCLE_LEASE_REQUIRED"):
        cycle.run_one_day(**options)
    assert not calls and options["cas"].counter == 13


def test_guarded_day_rechecks_etag_immediately_before_replace(cycle_case,monkeypatch):
    from agent37_v2.legacy_handoff_gate import LegacyPauseGuard
    from test_legacy_handoff_gate import pair,pins
    options,calls,_ = cycle_case
    cp,lk=pair()
    options["legacy_guard"] = LegacyPauseGuard(lambda:cp,lambda:lk,**pins(cp,lk))
    current = options["cas"].snapshot()
    latest = current
    monkeypatch.setattr(options["cas"],"snapshot",lambda:latest)
    options["run_worker"] = lambda *_, **__: {"receipt":True}
    def apply(_intent, _reader, **args):
        nonlocal latest
        latest=Snapshot(current.record_id,'"changed"',current.body)
        args["before_replace"]()
        calls.append(("sent",))
    monkeypatch.setattr(cycle,"append_verified_day",apply)
    with pytest.raises(Stop,match="ARCHIVE_CYCLE_SNAPSHOT_CHANGED"):
        cycle.run_one_day(**options)
    assert not calls and options["cas"].counter==13
