import hashlib
import hmac
import secrets
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends, HTTPException, Request, status

from .config import Settings, get_settings


@dataclass(frozen=True)
class Principal:
    user_id: uuid.UUID
    tenant_id: uuid.UUID
    role: str
    email: str


def normalise_email(email: str) -> str:
    return email.strip().lower()


def new_otp() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_otp(email: str, code: str, s: Settings) -> str:
    return hmac.new(s.jwt_secret.encode(), f"{normalise_email(email)}:{code}".encode(), hashlib.sha256).hexdigest()


def otp_matches(email: str, code: str, stored_hash: str, s: Settings) -> bool:
    return hmac.compare_digest(hash_otp(email, code, s), stored_hash)


def issue_token(p: Principal, s: Settings) -> str:
    now = datetime.now(UTC)
    claims = {
        "sub": str(p.user_id),
        "tid": str(p.tenant_id),
        "role": p.role,
        "email": p.email,
        "iat": now,
        "exp": now + timedelta(minutes=s.jwt_ttl_minutes),
        "typ": "session",
    }
    return jwt.encode(claims, s.jwt_secret, algorithm="HS256")


def issue_state(s: Settings) -> str:
    """Short-lived signed state for the Google OAuth round trip."""
    now = datetime.now(UTC)
    return jwt.encode(
        {"typ": "oauth_state", "nonce": secrets.token_urlsafe(16), "iat": now, "exp": now + timedelta(minutes=10)},
        s.jwt_secret,
        algorithm="HS256",
    )


def check_state(state: str, s: Settings) -> bool:
    try:
        return jwt.decode(state, s.jwt_secret, algorithms=["HS256"]).get("typ") == "oauth_state"
    except jwt.PyJWTError:
        return False


def _decode(token: str, s: Settings) -> Principal:
    try:
        c = jwt.decode(token, s.jwt_secret, algorithms=["HS256"])
        if c.get("typ") != "session":
            raise jwt.InvalidTokenError("wrong token type")
        return Principal(uuid.UUID(c["sub"]), uuid.UUID(c["tid"]), c["role"], c["email"])
    except (jwt.PyJWTError, KeyError, ValueError) as e:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired session") from e


UNSAFE = {"POST", "PUT", "PATCH", "DELETE"}


def current_principal(request: Request, s: Settings = Depends(get_settings)) -> Principal:
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        return _decode(auth[7:].strip(), s)
    token = request.cookies.get(s.cookie_name)
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not signed in")
    # Cookie sessions: block cross-site form posts. Browsers cannot add this header cross-site
    # without a CORS preflight, which this API does not allow.
    if request.method in UNSAFE and request.headers.get("x-requested-with") != "drishti":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Missing X-Requested-With header")
    return _decode(token, s)
