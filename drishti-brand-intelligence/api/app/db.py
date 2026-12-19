"""Database engine and tenant-scoped sessions.

Tenant isolation is enforced by Postgres row-level security (see migration 0001). Every
tenant-scoped request runs inside a transaction that does:

    SET LOCAL ROLE drishti_app;
    SELECT set_config('app.tenant_id', '<uuid>', true);

so even a buggy query without a tenant filter cannot read another tenant's rows.
"""

import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from .config import get_settings


@lru_cache
def get_engine() -> Engine:
    return create_engine(get_settings().database_url, pool_pre_ping=True, future=True)


@lru_cache
def _factory() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), expire_on_commit=False, future=True)


def _quote_role(role: str) -> str:
    if not role.replace("_", "").isalnum():
        raise ValueError("invalid role name")
    return f'"{role}"'


@contextmanager
def global_session() -> Iterator[Session]:
    """Session for tables without tenant data (users, login codes, tenants)."""
    s = _factory()()
    try:
        yield s
        s.commit()
    except Exception:
        s.rollback()
        raise
    finally:
        s.close()


@contextmanager
def tenant_session(tenant_id: uuid.UUID) -> Iterator[Session]:
    """Session bound to one tenant; RLS policies filter every tenant table."""
    s = _factory()()
    try:
        s.execute(text(f"SET LOCAL ROLE {_quote_role(get_settings().app_db_role)}"))
        s.execute(text("SELECT set_config('app.tenant_id', :t, true)"), {"t": str(tenant_id)})
        yield s
        s.commit()
    except Exception:
        s.rollback()
        raise
    finally:
        s.close()
