from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import Settings, get_settings
from ..db import global_session
from ..mailer import send_login_code
from ..models import AppUser, LoginCode, Membership, Tenant
from ..security import (
    Principal,
    check_state,
    current_principal,
    hash_otp,
    issue_state,
    issue_token,
    new_otp,
    normalise_email,
    otp_matches,
)

router = APIRouter(prefix="/auth", tags=["auth"])

GOOGLE_AUTH = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN = "https://oauth2.googleapis.com/token"


class CodeRequest(BaseModel):
    email: EmailStr


class CodeVerify(BaseModel):
    email: EmailStr
    code: str = Field(pattern=r"^\d{6}$")


class SessionOut(BaseModel):
    user_id: str
    tenant_id: str
    email: str
    role: str
    token: str


def _now() -> datetime:
    return datetime.now(UTC)


def _sign_in(db: Session, email: str, name: str | None = None, google_sub: str | None = None) -> Principal:
    """Find or create the user; first sign-in also creates their workspace (tenant)."""
    user = db.scalar(select(AppUser).where(AppUser.email == email))
    if user is None:
        user = AppUser(email=email, name=name, google_sub=google_sub)
        db.add(user)
        db.flush()
        tenant = Tenant(name=f"{(name or email.split('@')[0]).strip()}'s workspace")
        db.add(tenant)
        db.flush()
        db.add(Membership(tenant_id=tenant.id, user_id=user.id, role="owner"))
        db.flush()
    elif google_sub and not user.google_sub:
        user.google_sub = google_sub
    user.last_login_at = _now()
    m = db.scalar(select(Membership).where(Membership.user_id == user.id).order_by(Membership.created_at))
    if m is None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "User has no workspace")
    return Principal(user.id, m.tenant_id, m.role, user.email)


def _set_cookie(resp: Response, token: str, s: Settings) -> None:
    resp.set_cookie(
        s.cookie_name, token, max_age=s.jwt_ttl_minutes * 60, httponly=True,
        secure=s.cookie_secure, samesite="lax", path="/",
    )


@router.get("/config")
def auth_config(s: Settings = Depends(get_settings)) -> dict:
    return {"email_code": True, "google": s.google_enabled, "dev_echo_otp": s.echo_otp}


@router.post("/code")
def request_code(body: CodeRequest, s: Settings = Depends(get_settings)) -> dict:
    email = normalise_email(body.email)
    with global_session() as db:
        window_start = _now() - timedelta(minutes=s.otp_window_minutes)
        recent = db.scalar(
            select(func.count()).select_from(LoginCode)
            .where(LoginCode.email == email, LoginCode.created_at > window_start)
        )
        if recent >= s.otp_max_codes_per_window:
            raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Too many codes requested. Try again shortly.")
        code = new_otp()
        db.add(LoginCode(email=email, code_hash=hash_otp(email, code, s),
                         expires_at=_now() + timedelta(minutes=s.otp_ttl_minutes)))
    send_login_code(email, code, s)
    out = {"sent": True, "expires_in_minutes": s.otp_ttl_minutes}
    if s.echo_otp:
        out["dev_code"] = code
    return out


@router.post("/verify", response_model=SessionOut)
def verify_code(body: CodeVerify, response: Response, s: Settings = Depends(get_settings)) -> SessionOut:
    email = normalise_email(body.email)
    with global_session() as db:
        lc = db.scalar(
            select(LoginCode)
            .where(LoginCode.email == email, LoginCode.consumed_at.is_(None), LoginCode.expires_at > _now())
            .order_by(LoginCode.created_at.desc())
            .with_for_update()
        )
        if lc is None or lc.attempts >= s.otp_max_attempts:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Code expired or too many attempts. Ask for a new one.")
        if not otp_matches(email, body.code, lc.code_hash, s):
            lc.attempts += 1
            db.commit()
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "That code is not right.")
        lc.consumed_at = _now()
        p = _sign_in(db, email)
    token = issue_token(p, s)
    _set_cookie(response, token, s)
    return SessionOut(user_id=str(p.user_id), tenant_id=str(p.tenant_id), email=p.email, role=p.role, token=token)


@router.get("/google/start")
def google_start(s: Settings = Depends(get_settings)) -> RedirectResponse:
    if not s.google_enabled:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Google sign-in is not configured")
    q = urlencode({
        "client_id": s.google_client_id, "redirect_uri": s.google_redirect_uri, "response_type": "code",
        "scope": "openid email profile", "state": issue_state(s), "prompt": "select_account",
    })
    return RedirectResponse(f"{GOOGLE_AUTH}?{q}")


def exchange_google_code(code: str, s: Settings) -> dict:
    """Exchange the auth code and verify the ID token. Returns its verified claims."""
    from google.auth.transport import requests as g_requests
    from google.oauth2 import id_token

    r = httpx.post(GOOGLE_TOKEN, data={
        "code": code, "client_id": s.google_client_id, "client_secret": s.google_client_secret,
        "redirect_uri": s.google_redirect_uri, "grant_type": "authorization_code",
    }, timeout=10)
    if r.status_code != 200:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Google sign-in failed")
    return id_token.verify_oauth2_token(r.json()["id_token"], g_requests.Request(), s.google_client_id)


@router.get("/google/callback")
def google_callback(code: str, state: str, s: Settings = Depends(get_settings)) -> RedirectResponse:
    if not s.google_enabled:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Google sign-in is not configured")
    if not check_state(state, s):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid sign-in state")
    claims = exchange_google_code(code, s)
    if not claims.get("email_verified"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Google account email is not verified")
    with global_session() as db:
        p = _sign_in(db, normalise_email(claims["email"]), claims.get("name"), claims.get("sub"))
    resp = RedirectResponse(f"{s.web_base_url}/brands", status_code=302)
    _set_cookie(resp, issue_token(p, s), s)
    return resp


@router.post("/logout")
def logout(response: Response, s: Settings = Depends(get_settings)) -> dict:
    response.delete_cookie(s.cookie_name, path="/")
    return {"ok": True}


@router.get("/me")
def me(p: Principal = Depends(current_principal)) -> dict:
    with global_session() as db:
        t = db.get(Tenant, p.tenant_id)
    return {"user_id": str(p.user_id), "email": p.email, "role": p.role,
            "tenant": {"id": str(p.tenant_id), "name": t.name if t else None, "plan": t.plan if t else None}}
