"""AK-8d: 서명된 토큰의 앱·세션 구분과 서버 로그아웃."""
from uuid import uuid4

import pytest
from fastapi import Depends
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import text

from app.auth import get_current_user, get_optional_user
from app.main import create_app
from app.settings import Settings
from tests.conftest import TEST_SUPABASE_URL, USER_A_ID

SESSION = "/api/v1/auth/session"
LOGOUT = "/api/v1/auth/logout"


def client_for(url, jwks):
    app = create_app(Settings(app_env="test", database_url=url, supabase_url=TEST_SUPABASE_URL), jwks)
    app.state.writes = []

    @app.get("/optional")
    def optional(user=Depends(get_optional_user)):
        return user is not None

    @app.post("/write")
    def write(user=Depends(get_current_user)):
        app.state.writes.append(user.id)

    return TestClient(app)


def headers(token):
    return {"Authorization": f"Bearer {token}"}


def assert_denied(client, token):
    for method, path in (("GET", "/api/v1/me"), ("GET", "/optional"),
                         ("POST", SESSION), ("POST", "/write")):
        res = client.request(method, path, headers=headers(token))
        assert res.status_code == 401
        assert res.json()["error"]["code"] == "AUTH_INVALID"
        assert res.json()["error"]["message"] == "로그인 정보를 확인하지 못했어요. 다시 로그인해 주세요."


@pytest.mark.parametrize("claims", [
    {"client_id": value} for value in (None, "other", "", 1, ["test-client"], {}, True)
] + [{"is_anonymous": True}] + [
    {"session_id": value} for value in (None, "session-a", 123)
])
def test_invalid_before_db(refusing_db_url, fake_jwks_client, make_token, claims):
    with client_for(refusing_db_url, fake_jwks_client) as client:
        token = make_token(**claims)
        assert_denied(client, token)
        assert client.post(LOGOUT, headers=headers(token)).status_code == 401


def test_session_revocation(test_db_url, db_engine, fake_jwks_client, make_token):
    sid = str(uuid4())
    token = make_token(session_id=sid)
    h = headers(token)
    with client_for(test_db_url, fake_jwks_client) as client:
        assert client.post(SESSION, headers=h).status_code == 200
        assert client.get("/api/v1/me", headers=h).status_code == 200
        assert client.get("/optional", headers=h).json() is True
        assert client.post("/write", headers=h).status_code == 200
        for _ in range(2):
            assert client.post(LOGOUT, headers=h).status_code == 204
        assert_denied(client, token)
        assert_denied(client, make_token(session_id=sid, jti=str(uuid4())))
        assert_denied(client, make_token(session_id=sid, sub=str(uuid4())))
        assert len(client.app.state.writes) == 1
        other = headers(make_token(session_id=str(uuid4())))
        assert client.get("/api/v1/me", headers=other).status_code == 200
        assert client.post(SESSION, headers=other).status_code == 200
    with db_engine.connect() as conn:
        assert conn.execute(text("SELECT user_id::text, revoked_at IS NOT NULL FROM revoked_sessions "
                                 "WHERE session_id=:sid"), {"sid": sid}).all() == [(USER_A_ID, True)]


@pytest.mark.parametrize("env", ["local", "test", "production"])
def test_client_required(env, test_db_url, monkeypatch):
    monkeypatch.delenv("SUPABASE_CLIENT_ID")
    for overrides in ({}, {"supabase_client_id": " "}):
        with pytest.raises(ValidationError, match="SUPABASE_CLIENT_ID"):
            Settings(_env_file=None, app_env=env, database_url=test_db_url,
                     supabase_url=TEST_SUPABASE_URL, **overrides)
