import httpx
import pytest

from agent37_v2.master_readiness import drive_checks
from agent37_v2.state import Stop


def config():
    return {"records":{n:{"id":n+"_id","name":n+".json","folder":"parent_id","sha256":"a"*64}
                       for n in ("checkpoint","lock","state_db")}}


def test_readable_is_not_app_write_access():
    calls=[]
    def handler(req):
        calls.append(req.method)
        assert req.url.host=="www.googleapis.com"
        if req.url.path.endswith("/about"):
            return httpx.Response(200,json={"storageQuota":{"limit":"128","usage":"5"}})
        ident=req.url.path.split("/")[-1]
        return httpx.Response(200,json={"id":ident,"name":ident[:-3]+".json","parents":["parent_id"],
            "sha256Checksum":"a"*64,"trashed":False,"ownedByMe":True,
            "isAppAuthorized":False,"capabilities":{"canEdit":True}})
    result=drive_checks(config(),lambda:"fake",transport=httpx.MockTransport(handler))
    assert result["drive_free_bytes"]==123
    assert all(v=={"readable":True,"matches_pin":True,"account_can_edit":True,"app_authorized":False}
               for v in result["records"].values())
    assert calls==["GET"]*4


def test_rejects_duplicate_bindings_before_access():
    d=config()
    d["records"]["lock"]["id"]=d["records"]["checkpoint"]["id"]
    with pytest.raises(Stop,match="PREFLIGHT_PINS"):
        drive_checks(d,lambda:pytest.fail("unexpected auth"))


def test_redirect_never_receives_token():
    def handler(req):
        assert req.url.host=="www.googleapis.com"
        return httpx.Response(302,headers={"Location":"https://unexpected.invalid/"})
    result=drive_checks(config(),lambda:"fake",transport=httpx.MockTransport(handler))
    assert result["drive_free_bytes"] is None
    assert all(not x["readable"] for x in result["records"].values())
