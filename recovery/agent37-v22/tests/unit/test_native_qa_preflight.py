import pytest

from agent37_v2.native_qa_preflight import DAYS, PRIOR_REFS, check_readiness
from agent37_v2.state import Stop


class MetadataOnly:
    def __init__(self):
        self.items = {}
        self.folder = {"id": "qa", "mimeType": "application/vnd.google-apps.folder",
                       "trashed": False, "shared": False,
                       "permissions": [{"type": "user", "role": "owner"}],
                       "capabilities": {"canAddChildren": True}}

    def _get_json(self, url, params):
        assert url == "https://www.googleapis.com/drive/v3/files/qa"
        return self.folder

    def _metadata(self, file_id):
        return self.items[file_id]


@pytest.fixture
def case():
    remote = MetadataOnly()

    def item(file_id, folder, name):
        out = {"name": name, "size": 20, "sha256": "a" * 64}
        remote.items[file_id] = dict(out, folder=folder)
        return dict(out, drive_id=file_id)

    previous = item("day0", "original", "2025-09-28.parquet")
    ids = [item(f"day{i}", "original", day) for i, day in enumerate(DAYS, 1)]
    refs = {label: item(label, "prior", label) for label in PRIOR_REFS}
    cfg = {"drive_folder": "qa", "originals_folder": "original", "predecessor_read_folder": "prior",
           "predecessor_manifest": {"kind": "DW2_DIRECTORY", "folder": "prior", **refs}}
    return remote, cfg, ids, previous


def test_native_preflight_only_certifies_metadata(case):
    result = check_readiness(*case)
    assert result["source_metadata_checked"] == 4
    assert result["predecessor_metadata_checked"] == 3
    assert result["drive_upload_tested"] is result["lossless_tested"] is False
    assert "sha256" not in repr(result)


def test_native_preflight_rejects_shared_folder_and_changed_inputs(case):
    remote, cfg, ids, previous = case
    remote.folder["shared"] = True
    with pytest.raises(Stop, match="QA_FOLDER_ACCESS_NOT_PRIVATE_WRITABLE"):
        check_readiness(*case)
    remote.folder["shared"] = False
    remote.items["day2"]["sha256"] = "b" * 64
    with pytest.raises(Stop, match="QA_ORIGINAL_METADATA_MISMATCH"):
        check_readiness(*case)


def test_native_preflight_does_not_read_an_unapproved_predecessor_folder(case):
    remote, cfg, ids, previous = case
    cfg["predecessor_manifest"]["folder"] = "elsewhere"
    with pytest.raises(Stop, match="QA_PREDECESSOR_REFERENCE"):
        check_readiness(*case)
