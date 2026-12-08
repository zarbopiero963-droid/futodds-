from datetime import date, timedelta
from pathlib import Path
import sys
from unittest.mock import patch

import pytest

from agent37_v2.archive_service_profile import bind_profile, main
from agent37_v2.archive_master_checkpoint import digest
from agent37_v2.state import Stop, canonical


@pytest.fixture
def prepared(tmp_path):
    tmp_path.chmod(0o700)
    def write(name, obj):
        raw = canonical(obj)
        path = tmp_path / name
        path.write_bytes(raw)
        path.chmod(0o600)
        return str(path),digest(raw)
    preflight = {"schema":"ARCHIVE_PRODUCTION_PREFLIGHT_V2",
                 "scratch_workspace":str(tmp_path/"scratch"),
                 "drive":{"records":{k:{"id":k,"parent":"history-root","sha256":"a"*64} for k in
                                      ("checkpoint","lock","historic_snapshot")},
                          "destination":{"id":"destination"},
                          "origins":{"folder":"originals"}}}
    p,pin = write("preflight.json",preflight)
    first = date(2025,9,16)
    inventory, inventory_pin = write("inventory.json",{"files":[
        {"name":f"{first + timedelta(days=i)}.parquet","size":1,"expected_sha256":"b"*64,"file_id":f"original-{i}"}
        for i in range(437)]})
    previous = {"kind":"DW2_DIRECTORY","folder":"historical",
                "official_snapshot_manifest":{"path":"manifest.json","size":13246,"sha256":"c"*64},
                **{k:{"drive_id":k,"size":128,"sha256":"d"*64} for k in
                   ("reconciliation","partition_manifest","checksums")}}
    d = {"schema":"ARCHIVE_SERVICE_PROFILE_V1","preflight":p,"preflight_sha256":pin,
         "inventory":inventory,"inventory_sha256":inventory_pin,"predecessor":previous,
         "predecessor_sha256":digest(canonical(previous)), "legacy_etags":['"abcdef"','"bcdef0"'],
         "catalog":{"id":"new-catalog","title":"FUTODDS_ARCHIVE_CATALOG_"+"a"*32+".json"},
         "claim":{"id":"new-claim","title":"FUTODDS_ARCHIVE_WRITER_"+"a"*32+".json"},
         "segment_bytes":1024**2}
    with patch("agent37_v2.archive_service_profile.load_config",return_value=preflight):
        yield d,write


def test_checks_profile_and_refuses_to_claim_authority(prepared, monkeypatch, capsys):
    d,write=prepared
    name,sha=write("profile.json",d)
    profile=bind_profile(name,sha)
    assert profile["pins"]["destination"]=="destination"
    assert profile["first_candidate"]=="2025-09-29.parquet"
    monkeypatch.setattr(sys,"argv",["profile","--profile",name,"--sha256",sha])
    assert main()==0
    import json
    report=json.loads(capsys.readouterr().out)
    assert report=={"status":"PROFILE_BOUND_NO_AUTHORITY","baseline_records":13,
                    "inventory_count":437,"first_candidate":"2025-09-29.parquet",
                    "legacy_writer_excluded":False,"production_started":False}


@pytest.mark.parametrize(("change","code"),[
    ({"production_authorized":True},"ARCHIVE_SERVICE_PROFILE_SCHEMA"),
    ({"legacy_etags":['W/"abcdef"','"bcdef0"']},"ARCHIVE_SERVICE_PROFILE_ETAGS"),
    ({"predecessor_sha256":"f"*64},"ARCHIVE_SERVICE_PROFILE_PREDECESSOR"),
    ({"inventory_sha256":"f"*64},"ARCHIVE_SERVICE_PROFILE_PIN"),
    ({"claim":{"id":"checkpoint","title":"FUTODDS_ARCHIVE_WRITER_"+"1"*32+".json"}},"ARCHIVE_SERVICE_PROFILE_ALIAS"),
    ({"catalog":{"id":"original-13","title":"FUTODDS_ARCHIVE_CATALOG_"+"1"*32+".json"}},"ARCHIVE_SERVICE_PROFILE_ALIAS"),
])
def test_refuses_unbound_or_aliased_inputs(prepared, change, code):
    d,write=prepared
    with pytest.raises(Stop,match=code):
        bind_profile(*write("profile.json",{**d,**change}))


def test_refuses_unsafe_profile_mode(prepared):
    import os
    if os.name!="posix":
        pytest.skip("POSIX mode")
    d,write=prepared
    p,sha=write("profile.json",d)
    Path(p).chmod(0o644)
    with pytest.raises(Stop,match="ARCHIVE_SERVICE_PROFILE_PATH"):
        bind_profile(p,sha)
