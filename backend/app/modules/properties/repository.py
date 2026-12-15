from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.modules.auth.models import Company
from backend.app.modules.properties.models import ModerationStatus, Property, PropertyClick

class PropertyRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, values: dict, company_id: UUID) -> Property:
        item = Property(**values, company_id=company_id, moderation_status=ModerationStatus.PENDING, is_published=False)
        self.session.add(item)
        return await self.save(item)

    async def save(self, item: Property) -> Property:
        await self.session.commit()
        await self.session.refresh(item)
        return item

    async def delete(self, item: Property) -> None:
        await self.session.delete(item)
        await self.session.commit()

    async def get_for_update(self, property_id: UUID, company_id: UUID | None = None) -> Property | None:
        """Locks the row. With company_id, only that company's listing is found."""
        query = select(Property).where(Property.id == property_id).with_for_update()
        if company_id is not None:
            query = query.where(Property.company_id == company_id)
        return await self.session.scalar(query)

    async def get_own(self, property_id: UUID, company_id: UUID) -> Property | None:
        return await self.session.scalar(
            select(Property).where(Property.id == property_id, Property.company_id == company_id)
        )

    async def list_by_company(self, company_id: UUID, *, offset: int, limit: int) -> tuple[list[tuple[Property, int]], int]:
        since = datetime.now(timezone.utc) - timedelta(days=30)
        clicks = (
            select(func.count()).select_from(PropertyClick)
            .where(PropertyClick.property_id == Property.id, PropertyClick.created_at >= since)
            .correlate(Property).scalar_subquery()
        )
        own = Property.company_id == company_id
        rows = await self.session.execute(
            select(Property, clicks).where(own)
            .order_by(Property.created_at.desc(), Property.id).offset(offset).limit(limit)
        )
        total = await self.session.scalar(select(func.count()).select_from(Property).where(own))
        return [(row[0], row[1]) for row in rows], total or 0

    async def list_pending(self, *, limit: int) -> tuple[list[tuple[Property, str | None]], int]:
        pending = Property.moderation_status == ModerationStatus.PENDING
        rows = await self.session.execute(
            select(Property, Company.name).outerjoin(Company, Company.id == Property.company_id)
            .where(pending).order_by(Property.updated_at, Property.id).limit(limit)
        )
        total = await self.session.scalar(select(func.count()).select_from(Property).where(pending))
        return [(row[0], row[1]) for row in rows], total or 0

    async def published_with_keys(self, keys: set[str]) -> dict[str, list[tuple[Property, str | None]]]:
        found: dict[str, list[tuple[Property, str | None]]] = {}
        if not keys:
            return found
        rows = await self.session.execute(
            select(Property, Company.name).outerjoin(Company, Company.id == Property.company_id)
            .where(
                Property.match_key.in_(keys), Property.is_published.is_(True),
                Property.moderation_status == ModerationStatus.APPROVED,
            )
            .order_by(Property.price_brl, Property.id)
        )
        for item, company_name in rows:
            found.setdefault(item.match_key, []).append((item, company_name))
        return found
