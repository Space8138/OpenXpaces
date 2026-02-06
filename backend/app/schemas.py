from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class ImportErrorItem(BaseModel):
    index: int
    message: str


class ImportResult(BaseModel):
    imported: int
    skipped: int
    errors: list[ImportErrorItem]


class DealOut(BaseModel):
    id: int
    tenant: str
    street: str
    city: str
    state: str
    zip: Optional[str]
    size_sqft: int
    rent_psf: float
    lease_type: str
    lease_start_date: Optional[date]
    lease_term_months: Optional[int]
    data_source: Optional[str]
    created_at: datetime


class DealsResponse(BaseModel):
    items: list[DealOut]
    total: int
    page: int
    page_size: int


class MarketSummary(BaseModel):
    city: str
    state: str
    deal_count: int
    avg_rent_psf: Optional[float]
    lease_type_breakdown: dict[str, int]
