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
