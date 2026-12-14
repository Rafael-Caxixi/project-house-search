from uuid import UUID

from backend.app.modules.properties.matching import build_match_key
from backend.app.modules.properties.models import ModerationStatus, Property
from backend.app.modules.properties.repository import PropertyRepository
from backend.app.modules.properties.schemas import ModerationUpdate, PropertyCreate

# Changing only these keeps a published listing online. Anything else needs a new review.
LIVE_FIELDS = {"price_brl", "condo_fee_brl", "iptu_yearly_brl"}

class StaleReviewError(Exception):
    """The listing changed after the administrator opened it."""

def _values(payload: PropertyCreate) -> dict:
    values = payload.model_dump()
    values["state"] = values["state"].upper()
    values["complement"] = values["complement"] or None
    values["original_listing_url"] = str(values["original_listing_url"])
    values["image_urls"] = [str(url) for url in values["image_urls"]]
    values["image_url"] = str(values["image_url"]) if values["image_url"] else None
    return values

def address_key(item: Property) -> str | None:
    """The key this listing has when nobody asked to keep it separate."""
    return build_match_key(
        listing_type=str(getattr(item.listing_type, "value", item.listing_type)),
        property_type=item.property_type, postal_code=item.postal_code,
        street_number=item.street_number, complement=item.complement,
    )

class PropertyService:
    def __init__(self, repository: PropertyRepository) -> None:
        self.repository = repository

    async def create(self, payload: PropertyCreate, company_id: UUID) -> Property:
        values = _values(payload)
        key = address_key(Property(**values))
        return await self.repository.create({**values, "match_key": key}, company_id)

    async def update(self, property_id: UUID, payload: PropertyCreate, company_id: UUID) -> Property | None:
        item = await self.repository.get_for_update(property_id, company_id)
        if item is None:
            return None
        changed = {field: value for field, value in _values(payload).items() if getattr(item, field) != value}
        for field, value in changed.items():
            setattr(item, field, value)
        rejected = item.moderation_status == ModerationStatus.REJECTED
        if rejected or not changed.keys() <= LIVE_FIELDS:
            item.moderation_status = ModerationStatus.PENDING
            item.is_published = False
            item.rejection_reason = None
            item.match_key = None if item.keep_separate else address_key(item)
        return await self.repository.save(item)

    async def moderate(self, property_id: UUID, payload: ModerationUpdate) -> Property | None:
        item = await self.repository.get_for_update(property_id)
        if item is None:
            return None
        if item.updated_at != payload.reviewed_version:
            raise StaleReviewError
        approved = payload.status == "approved"
        item.moderation_status = ModerationStatus(payload.status)
        item.is_published = approved
        item.rejection_reason = None if approved else payload.rejection_reason
        item.keep_separate = payload.keep_separate
        item.match_key = None if payload.keep_separate else address_key(item)
        return await self.repository.save(item)
