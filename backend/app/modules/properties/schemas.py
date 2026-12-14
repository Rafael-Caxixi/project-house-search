from decimal import Decimal
from typing import Literal
from uuid import UUID
from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field

class PropertyCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=5, max_length=160)
    description: str = Field(min_length=20, max_length=10000)
    listing_type: Literal["sale", "rent"]
    property_type: Literal["apartment", "house", "studio", "land", "commercial"] = "apartment"
    price_brl: Decimal = Field(gt=0, le=1000000000)
    state: str = Field(min_length=2, max_length=2, pattern=r"^[A-Za-z]{2}$")
    city: str = Field(min_length=2, max_length=100)
    neighborhood: str = Field(min_length=2, max_length=100)
    street: str | None = Field(default=None, max_length=180)
    street_number: str | None = Field(default=None, max_length=20)
    complement: str | None = Field(default=None, max_length=120)
    postal_code: str | None = Field(default=None, pattern=r"^\d{5}-?\d{3}$")
    bedrooms: int = Field(default=0, ge=0, le=50)
    bathrooms: int = Field(default=0, ge=0, le=50)
    parking_spaces: int = Field(default=0, ge=0, le=50)
    area_sqm: Decimal | None = Field(default=None, gt=0, le=1000000)
    original_listing_url: AnyHttpUrl
    image_url: AnyHttpUrl | None = None

class ModerationUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["approved", "rejected"]

class PropertyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description: str
    listing_type: str
    moderation_status: str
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
