"""Token refresh tests with fake grants, no network or access to real secrets."""
import json

import httpx
import pytest

from agent37_v2.drive_v3_oauth import GoogleOAuth
from agent37_v2.state import Stop


def provision(path, **extra):
    path.write_text(json.dumps({"type":"authorized_user","client_id":"fixture-id",
                                "client_secret":"fixture-secret","refresh_token":"fixture-refresh",**extra}))
    path.chmod(0o600)
    return path


def test_refresh_reuses_token_and_renews_ahead_of_expiry(tmp_path):
    clock=[100]
    requests=[]
    def route(request):
        assert str(request.url)=="https://oauth2.googleapis.com/token"
        assert b"grant_type=refresh_token" in request.content
        requests.append(request)
        return httpx.Response(200,json={"access_token":f"test-token-{len(requests)}",
                                      "token_type":"Bearer","expires_in":120})
    config=provision(tmp_path/"grant.json")
    original=config.read_bytes()
    auth=GoogleOAuth(config,transport=httpx.MockTransport(route),clock=lambda:clock[0])
    try:
        assert auth()=="test-token-1"
        clock[0]+=59
        assert auth()=="test-token-1"
        clock[0]+=2
        assert auth()=="test-token-2"
        assert config.read_bytes()==original
    finally:
        auth.close()


def test_refuses_credential_file_with_non_google_endpoint(tmp_path):
    with pytest.raises(Stop,match="DRIVE_OAUTH_TYPE_OR_ENDPOINT"):
        GoogleOAuth(provision(tmp_path/"grant.json",token_uri="https://fixture.invalid/token"))
