import uuid

from app.config import get_settings
from app.routers import auth as auth_router

from .conftest import sign_in


def email():
    return f"a-{uuid.uuid4().hex[:8]}@example.com"


def test_code_login_creates_user_and_workspace(client):
    s = sign_in(client)
    r = client.get("/auth/me", headers=s["headers"])
    assert r.status_code == 200
    assert r.json()["tenant"]["name"].endswith("'s workspace") and r.json()["role"] == "owner"
    # The cookie set by /auth/verify also authenticates.
    assert client.get("/auth/me").status_code == 200


def test_same_email_returns_same_tenant(client):
    e = email()
    assert sign_in(client, e)["tenant_id"] == sign_in(client, e)["tenant_id"]


def test_email_is_case_insensitive(client):
    e = email()
    assert sign_in(client, e.upper())["user_id"] == sign_in(client, e)["user_id"]


def test_wrong_code_and_lockout(client):
    e = email()
    code = client.post("/auth/code", json={"email": e}).json()["dev_code"]
    bad = f"{(int(code) + 1) % 1_000_000:06d}"
    for _ in range(get_settings().otp_max_attempts):
        assert client.post("/auth/verify", json={"email": e, "code": bad}).status_code == 400
    # Locked even with the right code now.
    assert client.post("/auth/verify", json={"email": e, "code": code}).status_code == 400


def test_code_is_single_use(client):
    e = email()
    code = client.post("/auth/code", json={"email": e}).json()["dev_code"]
    assert client.post("/auth/verify", json={"email": e, "code": code}).status_code == 200
    assert client.post("/auth/verify", json={"email": e, "code": code}).status_code == 400


def test_rate_limit(client):
    e = email()
    for _ in range(get_settings().otp_max_codes_per_window):
        assert client.post("/auth/code", json={"email": e}).status_code == 200
    assert client.post("/auth/code", json={"email": e}).status_code == 429


def test_bad_inputs(client):
    assert client.post("/auth/code", json={"email": "not-an-email"}).status_code == 422
    assert client.post("/auth/verify", json={"email": email(), "code": "12ab56"}).status_code == 422
    assert client.get("/auth/me").status_code == 401
    assert client.get("/auth/me", headers={"Authorization": "Bearer junk"}).status_code == 401


def test_cookie_post_requires_header(client):
    sign_in(client)  # sets cookie
    r = client.post("/v1/brands/resolve", json={"name": "Kesar serum"})
    assert r.status_code == 403
    r = client.post("/v1/brands/resolve", json={"name": "Kesar serum"}, headers={"X-Requested-With": "drishti"})
    assert r.status_code == 200


def test_google_disabled_by_default(client):
    assert client.get("/auth/config").json()["google"] is False
    assert client.get("/auth/google/start", follow_redirects=False).status_code == 503


def test_google_flow_with_mocked_exchange(client, monkeypatch):
    s = get_settings()
    monkeypatch.setattr(s, "google_client_id", "cid")
    monkeypatch.setattr(s, "google_client_secret", "secret")
    r = client.get("/auth/google/start", follow_redirects=False)
    assert r.status_code == 307 and "accounts.google.com" in r.headers["location"]
    state = r.headers["location"].split("state=")[1].split("&")[0]
    assert client.get("/auth/google/callback", params={"code": "x", "state": "forged"},
                      follow_redirects=False).status_code == 400
    e = email()
    monkeypatch.setattr(auth_router, "exchange_google_code",
                        lambda code, s: {"email": e, "email_verified": True, "name": "Asha", "sub": "g-123" + e})
    r = client.get("/auth/google/callback", params={"code": "x", "state": state}, follow_redirects=False)
    assert r.status_code == 302 and r.headers["location"].endswith("/brands")
    assert client.get("/auth/me").json()["email"] == e
    monkeypatch.setattr(auth_router, "exchange_google_code",
                        lambda code, s: {"email": email(), "email_verified": False, "sub": "g-9"})
    assert client.get("/auth/google/callback", params={"code": "x", "state": state},
                      follow_redirects=False).status_code == 400
