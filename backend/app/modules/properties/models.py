import enum
import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text, false, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class ListingType(str, enum.Enum):
    SALE = "sale"
    RENT = "rent"

class ModerationStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class Property(Base):
    __tablename__ = "properties"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    listing_type: Mapped[ListingType] = mapped_column(
        Enum(ListingType, name="listing_type", values_callable=lambda enum_type: [item.value for item in enum_type]),
        nullable=False,
    )
    moderation_status: Mapped[ModerationStatus] = mapped_column(
        Enum(ModerationStatus, name="moderation_status", values_callable=lambda enum_type: [item.value for item in enum_type]),
        nullable=False,
        default=ModerationStatus.PENDING,
        index=True,
    )
    property_type: Mapped[str] = mapped_column(String(40), nullable=False, default="apartment")
    price_brl: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    state: Mapped[str] = mapped_column(String(2), nullable=False, index=True)
    city: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    neighborhood: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    street: Mapped[str | None] = mapped_column(String(180))
    street_number: Mapped[str | None] = mapped_column(String(20))
    complement: Mapped[str | None] = mapped_column(String(120))
    postal_code: Mapped[str | None] = mapped_column(String(9))
    bedrooms: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    bathrooms: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    parking_spaces: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    area_sqm: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    original_listing_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    image_url: Mapped[str | None] = mapped_column(String(2048))
    image_urls: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list, server_default="[]")
    condo_fee_brl: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    iptu_yearly_brl: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    # Listings sharing a match_key are offers for the same home; NULL means it stands alone.
    match_key: Mapped[str | None] = mapped_column(String(255), index=True)
    keep_separate: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=false())
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class PropertyClick(Base):
    """A visitor leaving for the agency's own page. Holds no visitor data."""
    __tablename__ = "property_clicks"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    property_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("properties.id", ondelete="SET NULL"), index=True)
    company_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
