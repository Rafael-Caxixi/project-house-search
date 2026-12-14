from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID
from pydantic import AfterValidator, AnyHttpUrl, BaseModel, ConfigDict, Field, model_validator

def _fits_column(url: AnyHttpUrl) -> AnyHttpUrl:
    if len(str(url)) > 2048:
        raise ValueError("the address must have at most 2048 characters")
    return url

WebAddress = Annotated[AnyHttpUrl, AfterValidator(_fits_column)]

class PropertyCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field(min_length=5, max_length=160)
    description: str = Field(min_length=20, max_length=10000)
    listing_type: Literal["sale", "rent"]
    property_type: Literal["apartment", "house", "studio", "land", "commercial"] = "apartment"
    price_brl: Decimal = Field(gt=0, le=1000000000, decimal_places=2)
    state: str = Field(min_length=2, max_length=2, pattern=r"^[A-Za-z]{2}$")
    city: str = Field(min_length=2, max_length=100)
    neighborhood: str = Field(min_length=2, max_length=100)
    street: str = Field(min_length=2, max_length=180)
    street_number: str = Field(min_length=1, max_length=20)
    complement: str | None = Field(default=None, max_length=120)
    postal_code: str = Field(pattern=r"^\d{5}-?\d{3}$")
    bedrooms: int = Field(default=0, ge=0, le=50)
    bathrooms: int = Field(default=0, ge=0, le=50)
    parking_spaces: int = Field(default=0, ge=0, le=50)
    area_sqm: Decimal | None = Field(default=None, gt=0, le=1000000, decimal_places=2)
    original_listing_url: WebAddress
    image_url: WebAddress | None = None
    image_urls: list[WebAddress] = Field(default_factory=list, max_length=10)
    condo_fee_brl: Decimal | None = Field(default=None, ge=0, le=10000000, decimal_places=2)
    iptu_yearly_brl: Decimal | None = Field(default=None, ge=0, le=10000000, decimal_places=2)

class ModerationUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    status: Literal["approved", "rejected"]
    # The updated_at the administrator was looking at, so nobody approves unseen changes.
    reviewed_version: datetime
    rejection_reason: str | None = Field(default=None, min_length=5, max_length=500)
    keep_separate: bool = False

    @model_validator(mode="after")
    def require_reason_to_reject(self):
        if self.status == "rejected" and not self.rejection_reason:
            raise ValueError("rejection_reason is required when rejecting")
        return self

class PropertyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description: str
    listing_type: str
    moderation_status: str
    rejection_reason: str | None
    property_type: str
    price_brl: Decimal
    state: str
    city: str
    neighborhood: str
    street: str | None
    street_number: str | None
    complement: str | None
    postal_code: str | None
    bedrooms: int
    bathrooms: int
    parking_spaces: int
    area_sqm: Decimal | None
    original_listing_url: str
    image_url: str | None
    image_urls: list[str]
    condo_fee_brl: Decimal | None
    iptu_yearly_brl: Decimal | None
    updated_at: datetime

class OwnProperty(PropertyRead):
    clicks_30d: int

class OwnPropertyPage(BaseModel):
    items: list[OwnProperty]
    total: int
    page: int
    page_size: int

class MatchingOffer(BaseModel):
    id: UUID
    title: str
    company_name: str | None
    price_brl: Decimal

class PendingProperty(PropertyRead):
    company_name: str | None
    keep_separate: bool
    matches: list[MatchingOffer]

class PendingPropertyPage(BaseModel):
    items: list[PendingProperty]
    total: int
