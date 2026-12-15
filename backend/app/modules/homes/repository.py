from uuid import UUID

from sqlalchemy import CTE, ColumnElement, String, Select, cast, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.modules.auth.models import Company
from backend.app.modules.homes.schemas import HomeFilters
from backend.app.modules.properties.models import ModerationStatus, Property

PUBLISHED = (
    Property.is_published.is_(True),
    Property.moderation_status == ModerationStatus.APPROVED,
)
# Listings with the same home key are offers for one home.
HOME_KEY = func.coalesce(Property.match_key, cast(Property.id, String))


def _plain(value) -> ColumnElement[str]:
    return func.lower(func.unaccent(value))


def _conditions(filters: HomeFilters) -> list[ColumnElement[bool]]:
    pairs = (
        (filters.listing_type, lambda value: Property.listing_type == value),
        (filters.property_type, lambda value: Property.property_type == value),
        (filters.state, lambda value: Property.state == value.upper()),
        (filters.min_price, lambda value: Property.price_brl >= value),
        (filters.max_price, lambda value: Property.price_brl <= value),
        (filters.min_area, lambda value: Property.area_sqm >= value),
        (filters.max_area, lambda value: Property.area_sqm <= value),
        (filters.bedrooms, lambda value: Property.bedrooms >= value),
        (filters.bathrooms, lambda value: Property.bathrooms >= value),
        (filters.parking_spaces, lambda value: Property.parking_spaces >= value),
    )
    conditions = [build(value) for value, build in pairs if value is not None]
    for column, value in ((Property.city, filters.city), (Property.neighborhood, filters.neighborhood)):
        if value and value.strip():
            conditions.append(_plain(column) == _plain(value.strip()))
    if filters.q and filters.q.strip():
        term = _plain(filters.q.strip())
        # strpos instead of LIKE, so % and _ typed by a visitor stay plain text.
        conditions.append(or_(
            func.strpos(_plain(Property.city), term) > 0,
            func.strpos(_plain(Property.neighborhood), term) > 0,
        ))
    return conditions


def _homes(conditions: list[ColumnElement[bool]], min_companies: int | None = None) -> CTE:
    """One row per home that has an offer meeting the conditions, led by its cheapest one."""
    totals = (
        select(
            HOME_KEY.label("home_key"),
            func.count().label("offer_count"),
            func.count(func.distinct(
                func.coalesce(cast(Property.company_id, String), cast(Property.id, String))
            )).label("company_count"),
        )
        .where(*PUBLISHED).group_by(HOME_KEY).cte("totals")
    )
    matching = (
        select(
            Property.id,
            HOME_KEY.label("home_key"),
            func.row_number().over(
                partition_by=HOME_KEY, order_by=(Property.price_brl, Property.created_at, Property.id)
            ).label("position"),
            func.min(Property.price_brl).over(partition_by=HOME_KEY).label("min_price"),
            func.max(Property.price_brl).over(partition_by=HOME_KEY).label("max_price"),
            func.max(Property.created_at).over(partition_by=HOME_KEY).label("latest"),
        )
        .where(*PUBLISHED, *conditions).cte("matching")
    )
    query = (
        select(
            matching.c.id, matching.c.home_key, matching.c.min_price, matching.c.max_price, matching.c.latest,
            totals.c.offer_count, totals.c.company_count,
        )
        .join(totals, totals.c.home_key == matching.c.home_key)
        .where(matching.c.position == 1)
    )
    if min_companies:
        query = query.where(totals.c.company_count >= min_companies)
    return query.cte("homes")


class HomeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def search(self, filters: HomeFilters) -> tuple[list[dict], int]:
        homes = _homes(_conditions(filters), filters.min_companies)
        total = await self.session.scalar(select(func.count()).select_from(homes)) or 0

        order = {
            "recent": homes.c.latest.desc(),
            "price_asc": homes.c.min_price.asc(),
            "price_desc": homes.c.min_price.desc(),
            "area_desc": Property.area_sqm.desc().nulls_last(),
        }[filters.sort]
        query = self._rows(homes).order_by(order, Property.id)
        return await self._load(query.offset((filters.page - 1) * filters.page_size).limit(filters.page_size)), total

    async def by_keys(self, keys: set[str]) -> dict[str, dict]:
        """Published homes among the given home keys."""
        if not keys:
            return {}
        rows = await self._load(self._rows(_homes([HOME_KEY.in_(keys)])))
        return {row["home_key"]: row for row in rows}

    @staticmethod
    def _rows(homes: CTE) -> Select:
        return (
            select(
                Property, Company.name.label("company_name"), homes.c.home_key, homes.c.min_price,
                homes.c.max_price, homes.c.offer_count, homes.c.company_count,
            )
            .join(homes, homes.c.id == Property.id)
            .outerjoin(Company, Company.id == Property.company_id)
        )

    async def _load(self, query: Select) -> list[dict]:
        return [
            {
                "property": row.Property,
                "home_key": row.home_key,
                "min_price_brl": row.min_price,
                "max_price_brl": row.max_price,
                "offer_count": row.offer_count,
                "company_count": row.company_count,
                "company_name": row.company_name if row.company_count == 1 else None,
            }
            for row in await self.session.execute(query)
        ]

    async def get_published(self, property_id: UUID) -> Property | None:
        return await self.session.scalar(select(Property).where(Property.id == property_id, *PUBLISHED))

    async def list_offers(self, home: Property) -> list[tuple[Property, str | None]]:
        same_home = Property.match_key == home.match_key if home.match_key else Property.id == home.id
        rows = await self.session.execute(
            select(Property, Company.name)
            .outerjoin(Company, Company.id == Property.company_id)
            .where(same_home, *PUBLISHED)
            .order_by(Property.price_brl, Property.created_at, Property.id)
        )
        return [(row[0], row[1]) for row in rows]

    async def places(self, q: str, listing_type: str | None, limit: int = 8) -> list[dict]:
        term = _plain(q.strip())
        conditions = [*PUBLISHED]
        if listing_type:
            conditions.append(Property.listing_type == listing_type)
        homes = func.count(func.distinct(HOME_KEY)).label("homes")
        cities = await self.session.execute(
            select(Property.city, Property.state, homes)
            .where(*conditions, func.strpos(_plain(Property.city), term) > 0)
            .group_by(Property.city, Property.state).order_by(homes.desc(), Property.city).limit(limit)
        )
        neighborhoods = await self.session.execute(
            select(Property.city, Property.state, Property.neighborhood, homes)
            .where(*conditions, func.strpos(_plain(Property.neighborhood), term) > 0)
            .group_by(Property.city, Property.state, Property.neighborhood)
            .order_by(homes.desc(), Property.neighborhood).limit(limit)
        )
        found = [{**row, "neighborhood": None} for row in cities.mappings()]
        found += [dict(row) for row in neighborhoods.mappings()]
        return found[:limit]
