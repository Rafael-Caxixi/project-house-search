from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.modules.properties.models import ModerationStatus, Property

class PropertyRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def search(
        self,
        *,
        listing_type: str | None,
        state: str | None,
        city: str | None,
        neighborhood: str | None,
        min_price: float | None,
        max_price: float | None,
        bedrooms: int | None,
        offset: int,
        limit: int,
    ) -> list[Property]:
        query = select(Property).where(
            Property.is_published.is_(True),
            Property.moderation_status == ModerationStatus.APPROVED,
        )
        if listing_type:
            query = query.where(Property.listing_type == listing_type)
        if state:
            query = query.where(Property.state == state.upper())
        if city:
            query = query.where(Property.city.ilike(f"%{city}%"))
        if neighborhood:
            query = query.where(Property.neighborhood.ilike(f"%{neighborhood}%"))
        if min_price is not None:
            query = query.where(Property.price_brl >= min_price)
        if max_price is not None:
            query = query.where(Property.price_brl <= max_price)
        if bedrooms is not None:
            query = query.where(Property.bedrooms >= bedrooms)
        result = await self.session.scalars(
            query.order_by(Property.created_at.desc(), Property.id).offset(offset).limit(limit)
        )
        return list(result.all())

    async def create(self, values: dict, company_id) -> Property:
        item = Property(**values, company_id=company_id, moderation_status=ModerationStatus.PENDING, is_published=False)
        self.session.add(item)
        await self.session.commit()
        await self.session.refresh(item)
        return item

    async def list_by_company(self, company_id, *, offset: int, limit: int) -> list[Property]:
        result = await self.session.scalars(
            select(Property)
            .where(Property.company_id == company_id)
            .order_by(Property.created_at.desc(), Property.id)
            .offset(offset)
            .limit(limit)
        )
        return list(result.all())

    async def list_pending(self, *, offset: int, limit: int) -> list[Property]:
        result = await self.session.scalars(
            select(Property)
            .where(
                Property.moderation_status == ModerationStatus.PENDING,
                Property.is_published.is_(False),
            )
            .order_by(Property.created_at.asc(), Property.id)
            .offset(offset)
            .limit(limit)
        )
        return list(result.all())
