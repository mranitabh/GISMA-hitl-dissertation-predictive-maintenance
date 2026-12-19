"""Entity resolution: turn a typed company or product name into a candidate brand graph.

The resolver is source-agnostic. Each `Source` contributes candidate entities and competitors and
declares its legal basis (master prompt §5). Phase 1 ships only the offline `CatalogueSource`;
Phase 2 adds licensed SERP and marketplace sources without changing callers.
"""

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Protocol
from urllib.parse import quote_plus

from .catalogue import CATEGORIES, REFERENCE_BRANDS

STOPWORDS = {"the", "and", "co", "pvt", "ltd", "private", "limited", "india", "by", "for", "of", "&"}


@dataclass
class EntityCandidate:
    type: str
    ref: str
    verified: bool
    source: str
    note: str = ""


@dataclass
class CompetitorCandidate:
    name: str
    typical_price: float | None
    strength: float
    reasons: list[str]
    source: str


@dataclass
class BrandCandidate:
    name: str
    slug: str
    category: str | None
    category_confidence: float
    category_alternatives: list[str]
    price_low: float | None
    price_high: float | None
    entities: list[EntityCandidate] = field(default_factory=list)
    competitors: list[CompetitorCandidate] = field(default_factory=list)


class Source(Protocol):
    key: str
    legal_basis: str

    def entities(self, name: str, slug: str, category: str | None) -> list[EntityCandidate]: ...

    def competitors(self, name: str, category: str, price_mid: float | None) -> list[CompetitorCandidate]: ...


def normalise_name(name: str) -> str:
    name = unicodedata.normalize("NFKC", name).strip()
    return re.sub(r"\s+", " ", name)[:200]


def slugify(name: str) -> str:
    ascii_ = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-")
    return s[:120] or "brand"


def tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS and len(t) > 1}


def classify(name: str) -> tuple[str | None, float, list[str]]:
    """Keyword classifier. Returns (category, confidence 0-1, ranked alternatives)."""
    toks = tokens(name)
    low = name.lower()
    scores: dict[str, float] = {}
    for key, cat in CATEGORIES.items():
        hits = sum(1 for kw in cat["keywords"] if (kw in toks if " " not in kw and "-" not in kw else kw in low))
        if hits:
            scores[key] = hits
    if not scores:
        return None, 0.0, list(CATEGORIES)
    ranked = sorted(scores, key=lambda k: -scores[k])
    total = sum(scores.values())
    return ranked[0], round(scores[ranked[0]] / total, 2), ranked[1:]


class CatalogueSource:
    key = "catalogue"
    legal_basis = "Drishti's own curated catalogue of brands; no external collection."

    def entities(self, name: str, slug: str, category: str | None) -> list[EntityCandidate]:
        compact = slug.replace("-", "")
        q = quote_plus(name)
        out = [
            EntityCandidate("website", f"https://{compact}.in", False, self.key, "Guessed domain, not checked"),
            EntityCandidate("website", f"https://{compact}.com", False, self.key, "Guessed domain, not checked"),
            EntityCandidate("instagram", f"@{compact}", False, self.key, "Likely handle, not checked"),
            EntityCandidate("marketplace_search", f"https://www.amazon.in/s?k={q}", True, self.key,
                            "Search page to track rank"),
            EntityCandidate("marketplace_search", f"https://www.flipkart.com/search?q={q}", True, self.key,
                            "Search page to track rank"),
            EntityCandidate("google_search", f"https://www.google.com/search?q={q}", True, self.key,
                            "Brand search to track share of voice"),
        ]
        if category in {"skincare", "haircare"}:
            out.append(EntityCandidate("marketplace_search", f"https://www.nykaa.com/search/result/?q={q}", True,
                                       self.key, "Search page to track rank"))
        return out

    def competitors(self, name: str, category: str, price_mid: float | None) -> list[CompetitorCandidate]:
        own = tokens(name)
        own_name = name.lower()
        lo, hi = CATEGORIES[category]["price"]
        mid = price_mid or (lo + hi) / 2
        out = []
        for cname, price, tags in REFERENCE_BRANDS.get(category, []):
            if cname.lower() in own_name:
                continue
            tag_toks = set().union(*(tokens(t) for t in tags))
            overlap = len(own & tag_toks)
            price_sim = max(0.0, 1 - abs(price - mid) / max(mid, 1))
            strength = round(0.5 + 0.3 * price_sim + 0.2 * min(overlap, 2) / 2, 3)
            reasons = [f"Same category: {CATEGORIES[category]['label']}"]
            if price_sim > 0.6:
                reasons.append("Similar price band")
            if overlap:
                reasons.append("Overlapping product terms: " + ", ".join(sorted(own & tag_toks)))
            out.append(CompetitorCandidate(cname, price, strength, reasons, self.key))
        return out


DEFAULT_SOURCES: list[Source] = [CatalogueSource()]


def resolve(name: str, category: str | None = None, sources: list[Source] | None = None,
            max_competitors: int = 8) -> BrandCandidate:
    sources = sources or DEFAULT_SOURCES
    clean = normalise_name(name)
    if not clean:
        raise ValueError("name is empty")
    slug = slugify(clean)
    guessed, conf, alts = classify(clean)
    if category is not None and category not in CATEGORIES:
        raise ValueError(f"unknown category {category!r}")
    cat = category or guessed
    if category:
        conf, alts = 1.0, [c for c in ([guessed] if guessed else []) + alts if c != category]
    lo, hi = CATEGORIES[cat]["price"] if cat else (None, None)
    cand = BrandCandidate(clean, slug, cat, conf, alts, lo, hi)
    seen_e: set[tuple[str, str]] = set()
    best: dict[str, CompetitorCandidate] = {}
    for src in sources:
        for e in src.entities(clean, slug, cat):
            if (e.type, e.ref) not in seen_e:
                seen_e.add((e.type, e.ref))
                cand.entities.append(e)
        if cat:
            mid = (lo + hi) / 2 if lo is not None else None
            for c in src.competitors(clean, cat, mid):
                k = c.name.lower()
                if k not in best or c.strength > best[k].strength:
                    best[k] = c
    cand.competitors = sorted(best.values(), key=lambda c: -c.strength)[:max_competitors]
    return cand
