import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from ..db import tenant_session
from ..models import AuditLog, Brand, BrandEntity, CompetitorLink
from ..resolver import CATEGORIES, normalise_name, resolve, slugify
from ..security import Principal, current_principal

router = APIRouter(prefix="/v1", tags=["brands"])


class ResolveIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    category: str | None = None


class EntityIn(BaseModel):
    type: str = Field(max_length=30)
    ref: str = Field(min_length=1, max_length=500)
    verified: bool = False
    source: str = Field(default="user", max_length=60)


class CompetitorIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    typical_price: float | None = Field(default=None, ge=0)
    strength: float = Field(default=0.5, ge=0, le=1)
    reasons: list[str] = Field(default_factory=list, max_length=10)
    source: str = Field(default="user", max_length=60)


class BrandIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    category: str
    price_low: float | None = Field(default=None, ge=0)
    price_high: float | None = Field(default=None, ge=0)
    entities: list[EntityIn] = Field(default_factory=list, max_length=50)
    competitors: list[CompetitorIn] = Field(default_factory=list, max_length=20)


def brand_out(b: Brand) -> dict:
    cat = CATEGORIES.get(b.category, {})
    return {
        "id": str(b.id), "name": b.name, "slug": b.slug, "category": b.category,
        "category_label": cat.get("label", b.category), "price_low": b.price_low, "price_high": b.price_high,
        "created_at": b.created_at.isoformat() if b.created_at else None,
        "entities": [{"id": str(e.id), "type": e.type, "ref": e.ref, "verified": e.verified, "source": e.source}
                     for e in b.entities],
        "competitors": [{"id": str(c.id), "name": c.name, "typical_price": c.typical_price, "strength": c.strength,
                         "reasons": c.reasons, "source": c.source} for c in b.competitors],
    }


@router.get("/categories")
def categories() -> list[dict]:
    return [{"key": k, "label": v["label"], "price_low": v["price"][0], "price_high": v["price"][1]}
            for k, v in CATEGORIES.items()]


@router.post("/brands/resolve")
def resolve_brand(body: ResolveIn, p: Principal = Depends(current_principal)) -> dict:
    try:
        c = resolve(body.name, body.category)
    except ValueError as e:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(e)) from e
    return {
        "name": c.name, "slug": c.slug, "category": c.category,
        "category_label": CATEGORIES[c.category]["label"] if c.category else None,
        "category_confidence": c.category_confidence, "category_alternatives": c.category_alternatives,
        "price_low": c.price_low, "price_high": c.price_high,
        "entities": [e.__dict__ for e in c.entities],
        "competitors": [x.__dict__ for x in c.competitors],
        "provenance": {"sources": ["catalogue"],
                       "note": "Phase 1 offline catalogue. Websites and handles are unverified guesses."},
    }


@router.post("/brands", status_code=status.HTTP_201_CREATED)
def create_brand(body: BrandIn, p: Principal = Depends(current_principal)) -> dict:
    if body.category not in CATEGORIES:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Unknown category")
    if body.price_low and body.price_high and body.price_low > body.price_high:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "price_low is above price_high")
    name = normalise_name(body.name)
    try:
        with tenant_session(p.tenant_id) as db:
            b = Brand(name=name, slug=slugify(name), category=body.category, price_low=body.price_low,
                      price_high=body.price_high, created_by=p.user_id, tenant_id=p.tenant_id)
            b.entities = [BrandEntity(tenant_id=p.tenant_id, **e.model_dump()) for e in body.entities]
            b.competitors = [CompetitorLink(tenant_id=p.tenant_id, **c.model_dump()) for c in body.competitors]
            db.add(b)
            db.flush()
            db.add(AuditLog(tenant_id=p.tenant_id, user_id=p.user_id, action="brand.create",
                            detail={"brand_id": str(b.id), "name": name}))
            db.flush()
            db.refresh(b)
            return brand_out(b)
    except IntegrityError as e:
        raise HTTPException(status.HTTP_409_CONFLICT, "You already track a brand with this name") from e


@router.get("/brands")
def list_brands(p: Principal = Depends(current_principal)) -> list[dict]:
    with tenant_session(p.tenant_id) as db:
        rows = db.scalars(select(Brand).options(selectinload(Brand.entities), selectinload(Brand.competitors))
                          .order_by(Brand.created_at.desc())).all()
        return [brand_out(b) for b in rows]


def load_brand(db, brand_id: uuid.UUID) -> Brand:
    b = db.scalar(select(Brand).where(Brand.id == brand_id)
                  .options(selectinload(Brand.entities), selectinload(Brand.competitors)))
    if b is None:  # Another tenant's brand is invisible under RLS, so it is also a 404.
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Brand not found")
    return b


@router.get("/brands/{brand_id}")
def get_brand(brand_id: uuid.UUID, p: Principal = Depends(current_principal)) -> dict:
    with tenant_session(p.tenant_id) as db:
        return brand_out(load_brand(db, brand_id))


@router.delete("/brands/{brand_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_brand(brand_id: uuid.UUID, p: Principal = Depends(current_principal)) -> None:
    with tenant_session(p.tenant_id) as db:
        b = load_brand(db, brand_id)
        db.delete(b)
        db.add(AuditLog(tenant_id=p.tenant_id, user_id=p.user_id, action="brand.delete",
                        detail={"brand_id": str(brand_id), "name": b.name}))
