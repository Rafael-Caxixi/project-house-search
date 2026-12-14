from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

ListingType = Literal["sale", "rent"]
PropertyType = Literal["apartment", "house", "studio", "land", "commercial"]
Sort = Literal["recent", "price_asc", "price_desc", "area_desc"]


class HomeFilters(BaseModel):
    """Public search parameters. Every field narrows the result."""
    listing_type: ListingType | None = None
    q: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, min_length=2, max_length=2)
    city: str | None = Field(default=None, max_length=100)
    neighborhood: str | None = Field(default=None, max_length=100)
    property_type: PropertyType | None = None
    min_price: Decimal | None = Field(default=None, ge=0)
    max_price: Decimal | None = Field(default=None, ge=0)
    bedrooms: int | None = Field(default=None, ge=0, le=50)
    bathrooms: int | None = Field(default=None, ge=0, le=50)
    parking_spaces: int | None = Field(default=None, ge=0, le=50)
    min_area: Decimal | None = Field(default=None, ge=0)
    max_area: Decimal | None = Field(default=None, ge=0)
    min_companies: int | None = Field(default=None, ge=1, le=100)
    sort: Sort = "recent"
    page: int = Field(default=1, ge=1, le=10000)
    page_size: int = Field(default=20, ge=1, le=60)


class HomeBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    listing_type: str
    property_type: str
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
    image_url: str | None
    image_urls: list[str]


class HomeSummary(HomeBase):
    # Equal for every offer of the same home.
    home_key: str
    min_price_brl: Decimal
    max_price_brl: Decimal
    offer_count: int
    company_count: int
    company_name: str | None


def to_summary(row: dict) -> HomeSummary:
    """Builds the public summary from a HomeRepository row."""
    base = HomeBase.model_validate(row["property"]).model_dump()
    return HomeSummary(**base, **{field: value for field, value in row.items() if field != "property"})


class HomePage(BaseModel):
    items: list[HomeSummary]
    total: int
    page: int
    page_size: int


class Offer(BaseModel):
    id: UUID
    company_name: str | None
    price_brl: Decimal
    condo_fee_brl: Decimal | None
    iptu_yearly_brl: Decimal | None


class HomeDetail(HomeBase):
    home_key: str
    description: str
    offers: list[Offer]


class Place(BaseModel):
    city: str
    state: str
    neighborhood: str | None
    homes: int
