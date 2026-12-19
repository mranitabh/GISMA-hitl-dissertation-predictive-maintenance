from .conftest import sign_in


def test_resolve_confirm_list_delete(client):
    s = sign_in(client)
    h = s["headers"]
    c = client.post("/v1/brands/resolve", json={"name": "Desi Crunch makhana"}, headers=h).json()
    assert c["category"] == "snacks" and c["competitors"] and c["provenance"]["sources"] == ["catalogue"]
    body = {"name": c["name"], "category": c["category"], "price_low": c["price_low"], "price_high": c["price_high"],
            "entities": [e for e in c["entities"] if e["verified"]],
            "competitors": [*c["competitors"][:4], {"name": "My own rival", "typical_price": 120}]}
    r = client.post("/v1/brands", json=body, headers=h)
    assert r.status_code == 201, r.text
    b = r.json()
    assert b["slug"] == "desi-crunch-makhana" and len(b["competitors"]) == 5
    assert {e["type"] for e in b["entities"]} >= {"marketplace_search"}
    assert client.post("/v1/brands", json=body, headers=h).status_code == 409
    assert [x["id"] for x in client.get("/v1/brands", headers=h).json()] == [b["id"]]
    assert client.delete(f"/v1/brands/{b['id']}", headers=h).status_code == 204
    assert client.get("/v1/brands", headers=h).json() == []


def test_validation(client):
    h = sign_in(client)["headers"]
    assert client.post("/v1/brands", json={"name": "X", "category": "nope"}, headers=h).status_code == 422
    assert client.post("/v1/brands", json={"name": "X", "category": "skincare", "price_low": 900, "price_high": 100},
                       headers=h).status_code == 422
    assert client.post("/v1/brands/resolve", json={"name": "x", "category": "nope"}, headers=h).status_code == 422
    assert client.get("/v1/brands/not-a-uuid", headers=h).status_code == 422
    assert client.get("/v1/categories").status_code == 200
    assert any(s["key"] == "catalogue" and s["enabled"] for s in client.get("/v1/sources").json())
