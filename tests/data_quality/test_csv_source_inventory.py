import hashlib
import json
from zipfile import ZipFile

import pytest

from futodds.warehouse.csv_source_inventory import verify_csv_inventory


def _fixture(tmp_path, names=("futodds_games_2026-10-12.csv",), dates=("2026-10-12",)):
    zips, manifests = tmp_path / "zip", tmp_path / "manifest"
    zips.mkdir()
    manifests.mkdir()
    archive = zips / "futodds_games_2026-10.zip"
    with ZipFile(archive, "w") as out:
        for i, name in enumerate(names):
            out.writestr(name, f"fixture\n{i}\n")
    data = archive.read_bytes()
    (manifests / "manifest_2026-10.json").write_text(json.dumps({
        "schema": "CSV_MASTER_ZIP_MANIFEST/v1", "status": "MASTER_PASS",
        "month": "2026-10", "source_zip_sha256": hashlib.sha256(data).hexdigest(),
        "source_zip_bytes": len(data), "csv_members_ok": len(dates),
        "dates": {"filename_dates": list(dates)},
    }))
    return zips, manifests, archive


def test_repeated_csv_inventory_is_identical(tmp_path):
    zips, manifests, _ = _fixture(tmp_path)
    one = verify_csv_inventory(zips, manifests)
    assert one == verify_csv_inventory(zips, manifests)
    assert one["source_zip_count"] == 1
    assert one["n_source_file_dates"] == 1
    assert one["api_calls_made"] == 0


@pytest.mark.hard
def test_same_size_corruption_refused(tmp_path):
    zips, manifests, archive = _fixture(tmp_path)
    raw = bytearray(archive.read_bytes())
    raw[-1] ^= 1
    archive.write_bytes(raw)
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        verify_csv_inventory(zips, manifests)


@pytest.mark.hard
@pytest.mark.parametrize("names", [
    ("futodds_games_2026-10-12.csv", "futodds_games_2026-10-13.csv"),
    ("futodds_games_2026-09-12.csv",),
])
def test_mismatching_csv_member_inventory_is_rejected(tmp_path, names):
    zips, manifests, _ = _fixture(tmp_path, names=names)
    with pytest.raises(ValueError, match="[Mm]ember"):
        verify_csv_inventory(zips, manifests)
