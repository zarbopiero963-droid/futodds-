import hashlib
import sqlite3

import pytest

from agent37_v2 import science
from agent37_v2.archive_research_index import coverage, refresh
from agent37_v2.archive_stage_queue import _MARKS
from agent37_v2.state import Stop, canonical
from agent37_v2.worker import VERSION


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def source_input(day, identity=None, change=None):
    if identity is None:
        identity = day
    def hash_id(tag):
        return _sha(f"{tag}:{identity}".encode())
    source = {"name":day+".parquet","size":10,"sha256":hash_id("source"),
              "drive_id":"s-"+identity}
    m = {"schema":VERSION, "source":source, "destination":"research-folder",
         "archive":{"size":42,"sha256":hash_id("zip"),"segments":[{"size":42,
                    "sha256":hash_id("part"),"drive_id":"p-"+identity,"index":0,"offset":0}]},
         "members":[source,{"name":"warehouse/normalized/fixtures.parquet","size":5,
                            "sha256":hash_id("normalized")}],
         "integrity":dict.fromkeys(_MARKS - {"MANIFEST_READBACK_PASS"}, True),
         "gates":{"intra":{"status":"MASTER_PASS_INTRA","gates":dict.fromkeys(science.INTRA,True)},
                  "specialized":dict.fromkeys(science.SPECIAL,True),
                  "cross":{"CROSS_FILE_RECONSTRUCTION_PASS":True}}}
    if change:
        change(m)
    raw = canonical(m)
    rec = canonical({"status":"VERIFIED","source":source,"integrity":dict.fromkeys(_MARKS,True),
                     "manifest":{"size":len(raw),"sha256":_sha(raw),"drive_id":"m-"+identity}})
    return rec,_sha(rec),raw,_sha(raw)


def test_refresh_is_atomic_idempotent_and_reports_holes(tmp_path):
    folder="research-folder"
    a,b,c=(source_input(f"2025-12-0{i}") for i in (1,2,3))
    assert refresh(tmp_path,(a,c),staging_folder=folder)==2
    assert coverage(tmp_path)["missing_between"]==1
    assert refresh(tmp_path,(a,b,c),staging_folder=folder)==1
    assert coverage(tmp_path)=={"days":3,"first":"2025-12-01","last":"2025-12-03",
        "missing_between":0,"archive_bytes":126,"segments":3,"normalized_members":3,
        "master_written":False,"fresh_full_archive_verified":False}
    with pytest.raises(Stop,match="EXISTING_DAY_CONFLICT"):
        refresh(tmp_path,(source_input("2025-12-04"),source_input("2025-12-02","different")),
                staging_folder=folder)
    assert coverage(tmp_path)["days"]==3
    with pytest.raises(sqlite3.IntegrityError):
        refresh(tmp_path,(source_input("2025-12-04","2025-12-03"),),staging_folder=folder)
    assert coverage(tmp_path)["days"]==3


@pytest.mark.parametrize("change", ["receipt","manifest","folder","offset","no_normalized","mixed_segment_id"])
def test_bad_provenance_never_creates_index(tmp_path,change):
    fixes={
        "folder":lambda m:m.update(destination="official-folder"),
        "offset":lambda m:m["archive"]["segments"][0].update(offset=1),
        "no_normalized":lambda m:m["members"][-1].update(name="raw/other.parquet"),
        "mixed_segment_id":lambda m:m["archive"]["segments"].append(m["archive"]["segments"][0].copy()),
    }
    rec,rsha,m,msha=source_input("2025-12-01",change=fixes.get(change))
    if change=="receipt":
        rec+=b" "
    if change=="manifest":
        m+=b" "
    with pytest.raises(Stop):
        refresh(tmp_path,((rec,rsha,m,msha),),staging_folder="research-folder")
    assert not list(tmp_path.iterdir())


def test_refuse_symlinked_index(tmp_path):
    (tmp_path/"research-manifest-index-v1.sqlite").symlink_to(tmp_path/"master.sqlite")
    with pytest.raises(Stop,match="RESEARCH_INDEX_PATH"):
        refresh(tmp_path,(source_input("2025-12-01"),),staging_folder="research-folder")
    assert not (tmp_path/"master.sqlite").exists()


def test_feed_uses_only_cursor_prefix_and_rejects_rollback(tmp_path):
    from datetime import date, timedelta
    from agent37_v2.archive_research_index import refresh_verified_queue
    from agent37_v2.master_transition import _mapping
    from agent37_v2.state import save

    state, research = tmp_path/"worker",tmp_path/"research"
    state.mkdir(mode=0o700)
    research.mkdir(mode=0o700)
    files=[]
    prior=None
    data={}
    for i in range(437):
        day=(date(2025,9,16)+timedelta(days=i)).isoformat()
        d=source_input(day,change=lambda m:m.update(previous=prior))
        receipt=_mapping(d[0])
        files.append(receipt["source"])
        if 13<=i<=15:
            r=state/day
            e=r/"evidence"
            r.mkdir(mode=0o700)
            e.mkdir(mode=0o700)
            save(r/"receipt.json",receipt)
            save(e/"manifest.readback.json",_mapping(d[2]))
            prior=receipt["manifest"]
            data[i]=d
    profile=state/"profile.json"
    inv=state/"queue-inventory.json"
    save(profile,{"source":files[13],"destination":"research-folder"})
    save(inv,{"files":[{"name":s["name"],"size":s["size"],"expected_sha256":s["sha256"],
                       "file_id":s["drive_id"]} for s in files]})
    pins=dict(profile_sha=_sha(profile.read_bytes()),inventory_sha=_sha(inv.read_bytes()),
              seed_receipt_sha=data[13][1])
    binding=_sha(canonical({"profile":pins["profile_sha"],"inventory":pins["inventory_sha"],
                           "seed_receipt":pins["seed_receipt_sha"]}))
    def cursor(n):
        payload={"next":n,"binding":binding,"predecessor_receipt":data[n-1][1]}
        save(state/"staged-queue-cursor.json",{"payload":payload,"sha256":_sha(canonical(payload))})
    def run():
        return refresh_verified_queue(worker_state=state,private_root=research,**pins)
    cursor(15)
    assert run()["inserted"]==2
    assert run()["inserted"]==0
    cursor(16)
    assert run()["inserted"]==1
    cursor(15)
    with pytest.raises(Stop,match="RESEARCH_CURSOR_ROLLBACK"):
        run()
    assert coverage(research)["days"]==3
