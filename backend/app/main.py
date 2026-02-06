from typing import Any

from fastapi import Body, Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session

from .db import Base, engine, get_db
from .models import Deal, Property, Tenant
from .normalization import normalize_deal, normalize_state
from .schemas import DealOut, DealsResponse, ImportErrorItem, ImportResult, MarketSummary


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Deal Intake & Explorer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _get_or_create_tenant(db: Session, name: str) -> Tenant:
    tenant = (
        db.query(Tenant)
        .filter(func.lower(Tenant.name) == name.lower())
        .one_or_none()
    )
    if tenant:
        return tenant
    tenant = Tenant(name=name)
    db.add(tenant)
    db.flush()
    return tenant


def _get_or_create_property(db: Session, street: str, city: str, state: str, zip_code: str | None) -> Property:
    filters = [
        func.lower(Property.street) == street.lower(),
        func.lower(Property.city) == city.lower(),
        func.lower(Property.state) == state.lower(),
    ]
    if zip_code:
        filters.append(Property.zip == zip_code)
    prop = db.query(Property).filter(and_(*filters)).one_or_none()
    if prop:
        return prop
    prop = Property(street=street, city=city, state=state, zip=zip_code)
    db.add(prop)
    db.flush()
    return prop


@app.post("/deals/import", response_model=ImportResult)
def import_deals(payload: list[dict[str, Any]] = Body(...), db: Session = Depends(get_db)):
    imported = 0
    skipped = 0
    errors: list[ImportErrorItem] = []

    for idx, raw in enumerate(payload):
        normalized, row_errors = normalize_deal(raw)
        if row_errors:
            skipped += 1
            errors.append(ImportErrorItem(index=idx, message="; ".join(row_errors)))
            continue

        tenant = _get_or_create_tenant(db, normalized.tenant_name)
        prop = _get_or_create_property(
            db,
            normalized.street,
            normalized.city,
            normalized.state,
            normalized.zip,
        )

        existing = (
            db.query(Deal)
            .filter(
                Deal.tenant_id == tenant.id,
                Deal.property_id == prop.id,
                Deal.lease_start_date == normalized.lease_start_date,
            )
            .first()
        )
        if existing:
            skipped += 1
            errors.append(ImportErrorItem(index=idx, message="Duplicate deal"))
            continue

        deal = Deal(
            tenant_id=tenant.id,
            property_id=prop.id,
            size_sqft=normalized.size_sqft,
            rent_psf=normalized.rent_psf,
            lease_type=normalized.lease_type,
            lease_start_date=normalized.lease_start_date,
            lease_term_months=normalized.lease_term_months,
            data_source=normalized.data_source,
        )
        db.add(deal)
        imported += 1

    db.commit()
    return ImportResult(imported=imported, skipped=skipped, errors=errors)


@app.get("/deals", response_model=DealsResponse)
def list_deals(
    city: str | None = None,
    state: str | None = None,
    min_sqft: int | None = Query(None, ge=0),
    max_sqft: int | None = Query(None, ge=0),
    min_rent: float | None = Query(None, ge=0),
    max_rent: float | None = Query(None, ge=0),
    lease_type: str | None = None,
    search: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),
    sort_by: str = Query("created"),
    sort_dir: str = Query("desc"),
    db: Session = Depends(get_db),
):
    query = db.query(Deal, Tenant, Property).join(Tenant).join(Property)

    if city:
        query = query.filter(Property.city.ilike(city))
    if state:
        query = query.filter(Property.state.ilike(normalize_state(state)))
    if min_sqft is not None:
        query = query.filter(Deal.size_sqft >= min_sqft)
    if max_sqft is not None:
        query = query.filter(Deal.size_sqft <= max_sqft)
    if min_rent is not None:
        query = query.filter(Deal.rent_psf >= min_rent)
    if max_rent is not None:
        query = query.filter(Deal.rent_psf <= max_rent)
    if lease_type:
        query = query.filter(Deal.lease_type == lease_type.upper())
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Tenant.name.ilike(pattern),
                Property.street.ilike(pattern),
                Property.city.ilike(pattern),
                Property.state.ilike(pattern),
            )
        )

    sort_map = {
        "rent": Deal.rent_psf,
        "size": Deal.size_sqft,
        "created": Deal.created_at,
    }
    sort_col = sort_map.get(sort_by, Deal.created_at)
    if sort_dir.lower() == "asc":
        query = query.order_by(sort_col.asc())
    else:
        query = query.order_by(sort_col.desc())

    total = query.count()
    rows = query.offset((page - 1) * page_size).limit(page_size).all()

    items = [
        DealOut(
            id=deal.id,
            tenant=tenant.name,
            street=prop.street,
            city=prop.city,
            state=prop.state,
            zip=prop.zip,
            size_sqft=deal.size_sqft,
            rent_psf=deal.rent_psf,
            lease_type=deal.lease_type,
            lease_start_date=deal.lease_start_date,
            lease_term_months=deal.lease_term_months,
            data_source=deal.data_source,
            created_at=deal.created_at,
        )
        for deal, tenant, prop in rows
    ]

    return DealsResponse(items=items, total=total, page=page, page_size=page_size)


@app.get("/analytics/market-summary", response_model=MarketSummary)
def market_summary(
    city: str = Query(...),
    state: str = Query(...),
    min_sqft: int | None = Query(None, ge=0),
    max_sqft: int | None = Query(None, ge=0),
    db: Session = Depends(get_db),
):
    base_query = (
        db.query(Deal)
        .join(Property)
        .filter(
            Property.city.ilike(city),
            Property.state.ilike(normalize_state(state)),
        )
    )

    if min_sqft is not None:
        base_query = base_query.filter(Deal.size_sqft >= min_sqft)
    if max_sqft is not None:
        base_query = base_query.filter(Deal.size_sqft <= max_sqft)

    deal_count = base_query.count()
    avg_rent = base_query.with_entities(func.avg(Deal.rent_psf)).scalar()
    breakdown_rows = (
        base_query.with_entities(Deal.lease_type, func.count(Deal.id))
        .group_by(Deal.lease_type)
        .all()
    )
    breakdown = {lease_type: count for lease_type, count in breakdown_rows}

    return MarketSummary(
        city=city,
        state=normalize_state(state),
        deal_count=deal_count,
        avg_rent_psf=round(avg_rent, 2) if avg_rent is not None else None,
        lease_type_breakdown=breakdown,
    )
