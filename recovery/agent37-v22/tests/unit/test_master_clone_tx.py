import json
from datetime import date, timedelta

import pytest

from agent37_v2.master_clone_tx import MasterCloneTransaction, initial_state, _digest, _json, _GATES
from agent37_v2.state import Stop
from test_drive_v2_cas import Fake

TITLE = "FUTODDS_QA_MASTER_TX_" + "a" * 32 + ".json"
BASE = b' {"last_master_pass":"2025-09-28","passed":13}\n'
PREV = {"baseline": "prior-certification"}
INVENTORY = [(date(2025,9,16)+timedelta(days=i)).isoformat()+".parquet" for i in range(437)]


class CloneDrive(Fake):
    def __init__(self):
        super().__init__()
        self.body = initial_state(BASE, INVENTORY, PREV)

    def request(self, req):
        response = super().request(req)
        if req.method == "GET" and not req.url.params.get("alt"):
            import httpx
            d = response.json()
            d["title"] = TITLE
            return httpx.Response(200, json=d)
        if req.method == "PUT" and response.status_code == 200:
            self.tag = f'"updated-{self.writes}"'
        return response

    def clone(self):
        import httpx
        return MasterCloneTransaction(file_id="file123", folder_id="folder123", title=TITLE,
                  access_token=lambda: "data", baseline_sha256=_digest(BASE), inventory=INVENTORY,
                  predecessor_sha256=_digest(_json(PREV)), transport=httpx.MockTransport(self.request))


def candidate(i=13, previous=PREV):
    source = {"name": INVENTORY[i]}
    body = _json({"source": source, "destination": "folder123", "previous": previous})
    ref = {"drive_id": f"manifest-{i}", "sha256": _digest(body), "size": len(body)}
    receipt = {"source": source, "manifest": ref, "status": "VERIFIED",
               "integrity": dict.fromkeys(_GATES, True)}
    return {"receipt": receipt, "manifest_bytes": body}


def test_fenced_restart_preserves_history_and_never_promotes():
    f = CloneDrive()
    first = f.clone()
    assert first.fence(expected_epoch=0, new_writer="first") == 1
    assert first.stage(epoch=1, writer="first", **candidate()) == "STAGED_NOT_PROMOTED"
    first.close()
    second = f.clone()
    assert second.status() == (1, "first", 1)
    assert second.fence(expected_epoch=1, new_writer="second") == 2
    with pytest.raises(Stop, match="TX_STALE_WRITER"):
        second.stage(epoch=1, writer="first", **candidate())
    assert second.stage(epoch=2, writer="second", **candidate()) == "ALREADY_STAGED"
    next_case = candidate(14, previous=candidate()["receipt"]["manifest"])
    assert second.stage(epoch=2, writer="second", **next_case) == "STAGED_NOT_PROMOTED"
    assert second.status() == (2, "second", 2)
    assert json.loads(f.body)["base"] == json.loads(initial_state(BASE, INVENTORY, PREV))["base"]
    second.close()


def test_timeout_after_write_recovers_by_read_no_retry():
    f = CloneDrive()
    one = f.clone()
    one.fence(expected_epoch=0, new_writer="first")
    f.timeout = True
    with pytest.raises(Stop, match="CAS_OUTCOME_UNKNOWN"):
        one.stage(epoch=1, writer="first", **candidate())
    one.close()
    two = f.clone()
    f.timeout = False
    assert two.status() == (1, "first", 1)
    assert two.stage(epoch=1, writer="first", **candidate()) == "ALREADY_STAGED"
    assert f.writes == 2
    two.close()


@pytest.mark.parametrize("record,error", [
    (candidate(14), "TX_SOURCE_OUT_OF_ORDER"),
    (candidate(previous={}), "TX_PREDECESSOR_MISMATCH"),
])
def test_bad_chain_cannot_write(record, error):
    f = CloneDrive()
    tx = f.clone()
    tx.fence(expected_epoch=0, new_writer="first")
    with pytest.raises(Stop, match=error):
        tx.stage(epoch=1, writer="first", **record)
    assert f.writes == 1
    tx.close()
