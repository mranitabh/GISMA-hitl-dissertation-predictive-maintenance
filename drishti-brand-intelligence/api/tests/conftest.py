import os
import uuid

import pytest

os.environ.setdefault("DRISHTI_DATABASE_URL", "postgresql+psycopg://drishti@localhost:5433/drishti_test")
os.environ["DRISHTI_ENV"] = "test"
os.environ["DRISHTI_DEV_ECHO_OTP"] = "true"

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.config import get_settings
from app.db import get_engine
from app.main import app

HERE = os.path.dirname(os.path.dirname(__file__))


@pytest.fixture(scope="session", autouse=True)
def fresh_db():
    get_settings.cache_clear()
    with get_engine().begin() as c:
        c.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public"))
    cfg = Config(os.path.join(HERE, "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", get_settings().database_url)
    command.upgrade(cfg, "head")
    yield


@pytest.fixture
def client():
    return TestClient(app)


def sign_in(client: TestClient, email: str | None = None) -> dict:
    email = email or f"user-{uuid.uuid4().hex[:8]}@example.com"
    r = client.post("/auth/code", json={"email": email})
    assert r.status_code == 200, r.text
    r = client.post("/auth/verify", json={"email": email, "code": r.json()["dev_code"]})
    assert r.status_code == 200, r.text
    return {**r.json(), "headers": {"Authorization": f"Bearer {r.json()['token']}"}}
