from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import relationship

from .db import Base


class Tenant(Base):
    __tablename__ = "tenants"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    deals = relationship("Deal", back_populates="tenant")


class Property(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True)
    street = Column(String(255), nullable=False)
    city = Column(String(120), nullable=False, index=True)
    state = Column(String(60), nullable=False, index=True)
    zip = Column(String(20))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    deals = relationship("Deal", back_populates="property")


class Deal(Base):
    __tablename__ = "deals"
    __table_args__ = (
        UniqueConstraint("tenant_id", "property_id", "lease_start_date", name="uq_deal_dedupe"),
    )

    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    property_id = Column(Integer, ForeignKey("properties.id"), nullable=False, index=True)
    size_sqft = Column(Integer, nullable=False, index=True)
    rent_psf = Column(Float, nullable=False, index=True)
    lease_type = Column(String(20), nullable=False, index=True)
    lease_start_date = Column(Date, index=True)
    lease_term_months = Column(Integer)
    data_source = Column(String(120))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    tenant = relationship("Tenant", back_populates="deals")
    property = relationship("Property", back_populates="deals")
