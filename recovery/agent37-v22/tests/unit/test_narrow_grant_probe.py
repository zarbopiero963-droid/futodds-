import json
import httpx
import pytest

from agent37_v2.drive_v3_oauth import GoogleOAuth
from agent37_v2.narrow_grant_probe import DRIVE_FILE, DRIVE_READ, compare_views
from agent37_v2.state import Stop

PINS={k:{"id":k,"parent":"bound_parent","sha256":"a"*64}
      for k in ("checkpoint","lock","historic_snapshot")}


def scope_response(tmp_path, scopes):
    p=tmp_path/"oauth.json"
    p.write_text(json.dumps({"type":"authorized_user","client_id":"test",
                             "client_secret":"example","refresh_token":"fixture"}))
    p.chmod(0o600)
    body={"access_token":"example-oauth","token_type":"Bearer","expires_in":3600}
    if scopes is not None:
        body["scope"]=scopes
    return GoogleOAuth(p,required_scopes={DRIVE_FILE},
                       transport=httpx.MockTransport(lambda r:httpx.Response(200,json=body)))


@pytest.mark.parametrize("scopes",[None,DRIVE_READ,DRIVE_FILE+" "+DRIVE_READ])
def test_refuses_unattested_or_wide_writer_scope(tmp_path,scopes):
    token=scope_response(tmp_path,scopes)
    try:
        with pytest.raises(Stop,match="SCOPES_UNATTESTED"):
            token()
    finally:token.close()


def test_accepts_exact_vendor_scope(tmp_path):
    token=scope_response(tmp_path,DRIVE_FILE)
    try:
        assert token()=="example-oauth"
    finally:token.close()


def dispatch(*, snapshot_code=404, can_edit=True, app_authorized=True, pin_match=True):
    def handle(req):
        assert req.method=="GET" and not req.content
        k=req.url.path.split("/")[-1]
        assert k in PINS and req.url.host=="www.googleapis.com"
        writer=req.headers["Authorization"]=="Bearer writer"
        if writer and k=="historic_snapshot" and snapshot_code!=200:
            return httpx.Response(snapshot_code)
        return httpx.Response(200,json={"id":k,"parents":["bound_parent"],"ownedByMe":True,
                              "trashed":False,"isAppAuthorized":app_authorized,
                              "sha256Checksum":("a" if pin_match else "b")*64,
                              "capabilities":{"canEdit":can_edit}})
    return httpx.MockTransport(handle)


def test_separated_scopes_have_read_only_preflight_not_pass_for_write():
    report=compare_views(PINS,"reader","writer",transport=dispatch())
    assert report["narrow_metadata_preflight"]
    assert report["historic_snapshot_hidden_to_writer"]
    assert not report["write_test_executed"] and not report["production_started"]


@pytest.mark.parametrize("bad",[{"snapshot_code":200},{"snapshot_code":429},
                                {"can_edit":False},{"app_authorized":False},{"pin_match":False}])
def test_refuses_ambiguous_grants(bad):
    assert not compare_views(PINS,"reader","writer",transport=dispatch(**bad))["narrow_metadata_preflight"]


def test_rejects_reused_token_or_unpinned_key():
    with pytest.raises(Stop,match="SEPARATE_TOKENS"):
        compare_views(PINS,"same","same",transport=dispatch())
    with pytest.raises(Stop,match="GRANT_PIN"):
        compare_views({**PINS,"lock":{**PINS["lock"],"id":"historic_snapshot"}},
                      "reader","writer",transport=dispatch())
