import json

from .conftest import sign_in


def make_brand(client, h):
    return client.post("/v1/brands", headers=h, json={
        "name": "Kesar saffron face serum", "category": "skincare",
        "competitors": [{"name": "Glowveda", "typical_price": 649, "strength": .9},
                        {"name": "Zed Rival", "strength": .6}]}).json()


def test_snapshot_shape_and_provenance(client):
    h = sign_in(client)["headers"]
    b = make_brand(client, h)
    s = client.get(f"/v1/brands/{b['id']}/snapshot", headers=h).json()
    assert s["provenance"]["mode"] == "simulated"
    assert [c["name"] for c in s["competitors"]] == ["Kesar saffron face serum", "Glowveda", "Zed Rival"]
    assert s["competitors"][1]["price"] == 649
    assert 5 <= s["rankings"]["brand_rank_index"] <= 99
    assert len(s["rankings"]["channels"]) == 6 and len(s["pulse"]["visitors_per_minute"]) == 60
    assert s["market"]["tam_inr"] > s["market"]["sam_inr"] > s["market"]["som_inr"]
    assert s["actions"] == sorted(s["actions"], key=lambda a: -a["impact_inr"])
    assert sum(s["leads"]["nps"].values()) == 100
    # Stable for the same brand: rankings do not jump between refreshes.
    s2 = client.get(f"/v1/brands/{b['id']}/snapshot", headers=h).json()
    assert s2["rankings"] == s["rankings"] and s2["market"]["cities"] == s["market"]["cities"]


def test_live_stream(client):
    h = sign_in(client)["headers"]
    b = make_brand(client, h)
    with client.stream("GET", f"/v1/brands/{b['id']}/live", params={"interval": 0, "limit": 3}, headers=h) as r:
        assert r.headers["content-type"].startswith("text/event-stream")
        # Without no-transform the Next.js proxy gzips the stream and holds every event in a buffer.
        assert "no-transform" in r.headers["cache-control"]
        events = [json.loads(line[6:]) for line in r.iter_lines() if line.startswith("data: ")]
    assert [e["seq"] for e in events] == [1, 2, 3]
    assert all(e["kind"] in {"order", "lead", "competitor_move"} and e["provenance"] == "simulated" for e in events)
