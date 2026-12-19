import pytest

from app.resolver import classify, resolve, slugify


def test_classify_and_slug():
    assert classify("Kesar saffron face serum")[0] == "skincare"
    assert classify("Desi Crunch makhana")[0] == "snacks"
    assert classify("Hisaab GST billing software")[0] == "b2b_saas"
    assert classify("Bijli S1 electric scooter")[0] == "ev_two_wheeler"
    assert classify("Zxqv")[0] is None
    assert slugify("  Kesar & Co. Serum ") == "kesar-co-serum"
    assert slugify("केसर") == "brand"


def test_resolve_builds_graph():
    c = resolve("Kesar saffron face serum")
    assert c.category == "skincare" and c.price_low == 299
    assert 5 <= len(c.competitors) <= 8
    assert c.competitors == sorted(c.competitors, key=lambda x: -x.strength)
    # Shared terms ("saffron", "serum") rank a close rival first.
    assert c.competitors[0].name == "Glowveda"
    assert any(e.type == "website" and not e.verified for e in c.entities)


def test_resolve_excludes_self_and_respects_category():
    c = resolve("Glowveda vitamin serum")
    assert "Glowveda" not in [x.name for x in c.competitors]
    c = resolve("Zxqv", category="fashion")
    assert c.category == "fashion" and c.category_confidence == 1.0 and c.competitors
    assert resolve("Zxqv").competitors == []
    with pytest.raises(ValueError):
        resolve("x", category="nope")
    with pytest.raises(ValueError):
        resolve("   ")
