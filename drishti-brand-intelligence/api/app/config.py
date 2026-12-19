from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration, read from environment variables prefixed DRISHTI_."""

    model_config = SettingsConfigDict(env_prefix="DRISHTI_", env_file=".env", extra="ignore")

    env: str = "dev"  # dev | test | prod
    database_url: str = "postgresql+psycopg://drishti@localhost:5433/drishti"
    # Role the app switches to inside every transaction so row-level security applies.
    # The connecting user must be a member of it (a superuser always is).
    app_db_role: str = "drishti_app"

    jwt_secret: str = "change-me-in-production-please-32b"
    jwt_ttl_minutes: int = 60 * 24 * 7
    cookie_name: str = "drishti_session"
    cookie_secure: bool = False

    otp_ttl_minutes: int = 10
    otp_max_attempts: int = 5
    otp_max_codes_per_window: int = 3
    otp_window_minutes: int = 10
    # In dev and test only, the login code is returned in the API response so you can sign in
    # without an email server. Never enabled when env == "prod".
    dev_echo_otp: bool = True

    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    mail_from: str = "Drishti <no-reply@drishti.local>"

    google_client_id: str | None = None
    google_client_secret: str | None = None
    # Must match the redirect URI registered in Google Cloud console.
    google_redirect_uri: str = "http://localhost:3000/api/auth/google/callback"
    web_base_url: str = "http://localhost:3000"

    @property
    def echo_otp(self) -> bool:
        return self.dev_echo_otp and self.env != "prod"

    @property
    def google_enabled(self) -> bool:
        return bool(self.google_client_id and self.google_client_secret)


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    if s.env == "prod" and (s.jwt_secret.startswith("change-me") or len(s.jwt_secret) < 32):
        raise RuntimeError("DRISHTI_JWT_SECRET must be set to a strong secret (32+ chars) in prod")
    return s
