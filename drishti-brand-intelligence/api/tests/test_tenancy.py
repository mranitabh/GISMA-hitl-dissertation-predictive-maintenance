import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError

from app.db import tenant_session
from app.models import Brand

from .conftest import sign_in

BODY = {"name": "Kesar saffron face serum", "category": "skincare",
        "competitors": [{"name": "Glowveda", "strength": 0.9}]}


def test_other_tenant_cannot_see_brand(client):
    a, b = sign_in(client), sign_in(client)
    brand = client.post("/v1/brands", json=BODY, headers=a["headers"]).json()
    assert client.get(f"/v1/brands/{brand['id']}", headers=a["headers"]).status_code == 200
    assert client.get(f"/v1/brands/{brand['id']}", headers=b["headers"]).status_code == 404
    assert client.get(f"/v1/brands/{brand['id']}/snapshot", headers=b["headers"]).status_code == 404
    assert client.delete(f"/v1/brands/{brand['id']}", headers=b["headers"]).status_code == 404
    assert client.get("/v1/brands", headers=b["headers"]).json() == []
    # Same name is allowed in a different tenant.
    assert client.post("/v1/brands", json=BODY, headers=b["headers"]).status_code == 201


def test_rls_blocks_unfiltered_queries_and_foreign_writes(client):
    import uuid
    a, b = sign_in(client), sign_in(client)
    client.post("/v1/brands", json={**BODY, "name": "Only in A"}, headers=a["headers"])
    ta, tb = uuid.UUID(a["tenant_id"]), uuid.UUID(b["tenant_id"])
    with tenant_session(tb) as db:
        names = db.scalars(select(Brand.name)).all()  # no WHERE clause at all
        assert "Only in A" not in names
        assert db.execute(text("SELECT count(*) FROM competitor_link WHERE tenant_id = :t"),
                          {"t": str(ta)}).scalar() == 0
    # WITH CHECK rejects writing into another tenant.
    with pytest.raises(DBAPIError, match="row-level security"), tenant_session(tb) as db:
        db.add(Brand(name="Sneaky", slug="sneaky", category="skincare", tenant_id=ta))
        db.flush()


def test_no_tenant_context_sees_nothing():
    from app.db import get_engine
    with get_engine().connect() as c:
        c.execute(text("SET ROLE drishti_app"))
        assert c.execute(text("SELECT count(*) FROM brand")).scalar() == 0
        c.rollback()
