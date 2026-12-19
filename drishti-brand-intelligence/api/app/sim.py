"""Deterministic simulator for the Phase 1 dashboard.

Every payload is labelled `provenance.mode = "simulated"`. Phases 2-3 replace each section with
real pipelines while keeping the response shape, so the web app does not change.
The brand's own confirmed competitors are used, so the competitor section reflects real user input.
"""

import hashlib
import random
from datetime import UTC, datetime

from .resolver.catalogue import CATEGORIES

CITIES = [("Mumbai", 1), ("Delhi NCR", 1), ("Bengaluru", 1), ("Hyderabad", 1), ("Chennai", 1), ("Pune", 1),
          ("Kolkata", 1), ("Ahmedabad", 2), ("Jaipur", 2), ("Lucknow", 2), ("Indore", 2), ("Surat", 2),
          ("Coimbatore", 2), ("Kochi", 2), ("Nagpur", 2), ("Bhubaneswar", 2), ("Vizag", 2), ("Patna", 3),
          ("Guwahati", 3), ("Ludhiana", 3), ("Ranchi", 3), ("Dehradun", 3)]
MOVES = ["Cut price 12% on Flipkart", "Launched a Hindi influencer drive", "Added COD in 140 pincodes",
         "Out of stock on Blinkit in Bengaluru", "New combo pack launched", "Running a festive coupon",
         "Doubled Google ad spend", "Got 2,300 new reviews this week", "Opened a Tier-2 distributor",
         "Launched a WhatsApp catalogue"]
FESTIVALS = [("Republic Day sales", "late January", 1.6), ("Wedding season", "January to February", 1.4),
             ("Valentine's week", "February", 1.2), ("Holi", "March", 1.5),
             ("Financial year-end budgets", "March", 1.3)]
SURVEY = ["Price felt high", "No cash on delivery", "Delivery too slow", "Not enough reviews", "Just browsing"]
FIRST = ["Aarav", "Diya", "Kabir", "Meera", "Rohan", "Ishita", "Vikram", "Ananya", "Farhan", "Lakshmi", "Arjun",
         "Sneha", "Harpreet", "Nikhil", "Pooja", "Tenzin"]
PROVENANCE = {"mode": "simulated",
              "note": "Sample data generated for this brand. Connect GA4, Shopify and marketplaces in later phases."}


def _rng(*parts: str) -> random.Random:
    return random.Random(int(hashlib.sha256("|".join(parts).encode()).hexdigest()[:16], 16))


def _b2b(cat: str) -> bool:
    return cat == "b2b_saas"


def _lead(r: random.Random, cat: str) -> dict:
    src = r.choice(["Google", "LinkedIn", "IndiaMART", "Website", "WhatsApp"] if _b2b(cat)
                   else ["WhatsApp", "Instagram", "Google", "Website", "Missed call"])
    return {"name": f"{r.choice(FIRST)} {r.choice('SKRMPD')}.", "source": src, "city": r.choice(CITIES)[0],
            "score": r.randint(30, 98), "waiting_minutes": r.randint(1, 240)}


def snapshot(brand: dict, now: datetime | None = None) -> dict:
    now = now or datetime.now(UTC)
    cat = brand["category"]
    c = CATEGORIES[cat]
    r = _rng(brand["id"])
    price = ((brand.get("price_low") or c["price"][0]) + (brand.get("price_high") or c["price"][1])) / 2
    aov = c["aov"]
    me = {"name": brand["name"], "price": round(price * r.uniform(.95, 1.05)), "rating": round(r.uniform(3.9, 4.5), 1),
          "sentiment": r.randint(55, 78), "share_of_voice": r.randint(9, 19), "latest_move": None, "is_you": True}
    rivals = []
    for comp in brand.get("competitors", [])[:8]:
        rr = _rng(brand["id"], comp["name"])
        rivals.append({"name": comp["name"],
                       "price": round(comp.get("typical_price") or price * rr.uniform(.7, 1.5)),
                       "rating": round(rr.uniform(3.6, 4.6), 1), "sentiment": rr.randint(40, 85),
                       "share_of_voice": rr.randint(6, 26), "latest_move": rr.choice(MOVES), "is_you": False})
    rival_names = [x["name"] for x in rivals] or ["Category leader"]

    ranks = []
    for ch in c["channels"]:
        rank = r.randint(1, 14)
        hist, x = [], max(1, rank + r.randint(-4, 6))
        for _ in range(13):
            x = max(1, x + r.randint(-2, 2))
            hist.append(x)
        hist.append(rank)
        ranks.append({"channel": ch, "rank": rank, "change_24h": r.randint(-3, 4), "history_14d": hist,
                      "share_of_shelf": r.randint(4, 22), "leader": r.choice(rival_names)})
    avg_rank = sum(x["rank"] for x in ranks) / len(ranks)
    bri = max(5, min(99, round(100 - avg_rank * 5 + me["sentiment"] / 10)))

    cities = []
    for name, tier in CITIES:
        d = r.uniform(55, 100) if tier == 1 else r.uniform(40, 92) if tier == 2 else r.uniform(25, 75)
        share = r.uniform(.45, .95) if tier == 1 else r.uniform(.12, .6)
        cities.append({"city": name, "tier": tier, "demand_index": round(d, 1), "your_index": round(d * share, 1),
                       "gap": round(d * (1 - share), 1)})
    cities.sort(key=lambda x: -x["gap"])
    tiers = []
    for t in (1, 2, 3):
        cs = [x for x in cities if x["tier"] == t]
        tiers.append({"tier": t, "demand_index": round(sum(x["demand_index"] for x in cs) / len(cs), 1),
                      "your_index": round(sum(x["your_index"] for x in cs) / len(cs), 1)})
    tam = {"skincare": 4.2e10, "haircare": 3.1e10, "snacks": 9.6e10, "beverages": 7.4e10,
           "ev_two_wheeler": 5.1e11, "fashion": 1.9e11, "b2b_saas": 2.4e10}[cat]
    sam = tam * r.uniform(.18, .3)
    som = sam * r.uniform(.04, .09)

    # Live-ish counters: deterministic per brand and minute of the day, so refreshes move gently.
    day_r = _rng(brand["id"], now.strftime("%Y-%m-%d"))
    scale = .25 if _b2b(cat) else .6 if cat == "ev_two_wheeler" else 1
    minute = now.hour * 60 + now.minute
    clicks = int(day_r.uniform(9e3, 26e3) * (.3 if _b2b(cat) else 1) * max(minute, 60) / 1440)
    orders = max(1, int(clicks * day_r.uniform(.009, .02) * (.06 if cat == "ev_two_wheeler" else .3 if _b2b(cat) else 1)))
    visitors, v = [], day_r.uniform(180, 420) * scale
    for i in range(60):
        v = max(20, v * _rng(brand["id"], str(minute - 59 + i)).uniform(.94, 1.07))
        visitors.append(round(v, 1))
    order_label = "Trials" if _b2b(cat) else "Bookings" if cat == "ev_two_wheeler" else "Orders"
    pay = ({"Bank transfer": 55, "UPI": 25, "Cards": 20} if _b2b(cat) else
           {"UPI": r.randint(55, 68), "COD": r.randint(16, 26), "Cards": r.randint(8, 14),
            "EMI": r.randint(12, 20) if cat == "ev_two_wheeler" else r.randint(1, 4)})
    sources = ({"Google search": 38, "LinkedIn": 24, "IndiaMART": 16, "Referrals": 14, "YouTube": 8} if _b2b(cat) else
               {"Instagram & Reels": r.randint(20, 34), "Google search": r.randint(18, 30),
                "Marketplaces": r.randint(12, 24), "WhatsApp": r.randint(6, 14), "YouTube": r.randint(4, 12)})
    leads = [_lead(r, cat) for _ in range(14)]
    survey = {s: r.randint(20, 140) for s in SURVEY}
    promoters, passives = r.randint(38, 58), r.randint(22, 34)
    revenue = orders * aov

    # Next best actions, valued in rupees from the numbers above.
    monthly = revenue * 30
    g1, g2 = cities[0], cities[1]
    weak = max(ranks, key=lambda x: x["rank"])
    cheap = min(rivals, key=lambda x: x["price"]) if rivals else None
    hot = sum(1 for lead in leads if lead["score"] > 75)
    top_reason = max(survey, key=survey.get)
    actions = [
        {"title": f"Move ad budget into {g1['city']} and {g2['city']}",
         "why": f"Demand there is {g1['demand_index'] / g1['your_index']:.1f}× and {g2['demand_index'] / g2['your_index']:.1f}× "
                "your current share. Run regional-language creatives and switch on COD for those pincodes.",
         "impact_inr": monthly * .07, "period": "a month", "evidence": "market.cities"},
        {"title": f"Win back {weak['channel']}: you sit at #{weak['rank']}",
         "why": f"{weak['leader']} holds #1. Fix the listing title, add more images and push reviews past the top-3 average.",
         "impact_inr": monthly * .04, "period": "a month", "evidence": "rankings"},
        {"title": f"Call {hot} hot leads before evening",
         "why": "Leads scoring above 75 convert far better when answered within the hour. Reply on WhatsApp.",
         "impact_inr": hot * aov * .28, "period": "this week", "evidence": "leads"},
        {"title": f"Fix “{top_reason.lower()}”",
         "why": "It is the top reason browsers give for leaving without buying.",
         "impact_inr": monthly * .04, "period": "a month", "evidence": "survey"},
        {"title": f"Book creators now for {FESTIVALS[0][0]}",
         "why": f"Demand runs about {FESTIVALS[0][2]}× normal in {FESTIVALS[0][1]}; creator rates rise near the date.",
         "impact_inr": monthly * .05, "period": "in the window", "evidence": "market.festivals"},
    ]
    if cheap:
        actions.append({"title": f"Answer {cheap['name']} without a price war",
                        "why": f"They sell at ₹{cheap['price']:,} against your ₹{me['price']:,}. A bundle keeps margin.",
                        "impact_inr": monthly * .025, "period": "protected a month", "evidence": "competitors"})
    for a in actions:
        a["impact_inr"] = round(a["impact_inr"])
    actions.sort(key=lambda a: -a["impact_inr"])

    return {
        "brand": {"id": brand["id"], "name": brand["name"], "category": cat, "category_label": c["label"]},
        "generated_at": now.isoformat(),
        "provenance": PROVENANCE,
        "pulse": {
            "on_site_now": round(visitors[-1] * 4.2), "clicks_today": clicks, "orders_today": orders,
            "order_label": order_label, "conversion_pct": round(orders / max(clicks, 1) * 100, 2),
            "revenue_today_inr": revenue, "leads_today": int(day_r.uniform(60, 240) * max(minute, 60) / 1440),
            "visitors_per_minute": visitors,
            "funnel": [{"stage": "Clicks", "value": clicks}, {"stage": "Product views", "value": round(clicks * .62)},
                       {"stage": "Added to cart", "value": round(clicks * .09)},
                       {"stage": "Checkout", "value": round(orders * 1.7)},
                       {"stage": "Trial" if _b2b(cat) else "Paid", "value": orders}],
            "payment_mix_pct": pay, "traffic_sources_pct": sources,
        },
        "rankings": {"brand_rank_index": bri, "channels": ranks},
        "competitors": [me, *rivals],
        "market": {"tam_inr": round(tam), "sam_inr": round(sam), "som_inr": round(som), "cities": cities,
                   "tiers": tiers,
                   "festivals": [{"name": f[0], "when": f[1], "multiplier": f[2]} for f in FESTIVALS]},
        "leads": {"items": leads, "survey": survey, "survey_question": "What stopped you from buying today?",
                  "nps": {"promoters": promoters, "passives": passives, "detractors": 100 - promoters - passives}},
        "actions": actions,
    }


def live_event(brand: dict, seq: int, competitor_names: list[str]) -> dict:
    cat = brand["category"]
    r = random.Random()
    k = r.random()
    ts = datetime.now(UTC).isoformat()
    if k < .5:
        return {"seq": seq, "ts": ts, "kind": "order", "city": r.choice(CITIES)[0],
                "amount_inr": round(CATEGORIES[cat]["aov"] * r.uniform(.6, 1.6)),
                "payment": r.choice(["UPI", "UPI", "UPI", "COD", "Cards"]), "provenance": "simulated"}
    if k < .85:
        return {"seq": seq, "ts": ts, "kind": "lead", **_lead(r, cat), "provenance": "simulated"}
    return {"seq": seq, "ts": ts, "kind": "competitor_move",
            "competitor": r.choice(competitor_names or ["A competitor"]), "move": r.choice(MOVES),
            "provenance": "simulated"}
