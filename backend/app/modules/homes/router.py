import re
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.config import settings
from backend.app.core.database import get_session
from backend.app.modules.homes.repository import HomeRepository
from backend.app.modules.homes.schemas import (
    HomeBase, HomeDetail, HomeFilters, HomePage, ListingType, Offer, Place, to_summary,
)
from backend.app.modules.properties.models import Property, PropertyClick

router = APIRouter(tags=["homes"])

VISIT_COOKIE = "morada_visit"
VISIT_WINDOW_SECONDS = 30 * 60
ROBOT = re.compile(r"bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|curl|wget|python|headless", re.I)


async def _published_or_404(repository: HomeRepository, property_id: UUID) -> Property:
    item = await repository.get_published(property_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Home not found")
    return item


@router.get("/homes", response_model=HomePage)
async def search_homes(
    filters: Annotated[HomeFilters, Query()], session: AsyncSession = Depends(get_session),
):
    rows, total = await HomeRepository(session).search(filters)
    return HomePage(items=[to_summary(row) for row in rows], total=total, page=filters.page, page_size=filters.page_size)


@router.get("/homes/{property_id}", response_model=HomeDetail)
async def get_home(property_id: UUID, session: AsyncSession = Depends(get_session)):
    repository = HomeRepository(session)
    item = await _published_or_404(repository, property_id)
    offers = [
        Offer(
            id=offer.id, company_name=company, price_brl=offer.price_brl,
            condo_fee_brl=offer.condo_fee_brl, iptu_yearly_brl=offer.iptu_yearly_brl,
        )
        for offer, company in await repository.list_offers(item)
    ]
    return HomeDetail(
        **HomeBase.model_validate(item).model_dump(), home_key=item.match_key or str(item.id),
        description=item.description, offers=offers,
    )


@router.get("/places", response_model=list[Place])
async def suggest_places(
    q: str = Query(min_length=2, max_length=100),
    listing_type: ListingType | None = None,
    session: AsyncSession = Depends(get_session),
):
    return await HomeRepository(session).places(q, listing_type) if q.strip() else []


@router.get("/properties/{property_id}/visit", response_class=RedirectResponse, status_code=302)
async def visit_listing(property_id: UUID, request: Request, session: AsyncSession = Depends(get_session)):
    """Sends the visitor to the agency. The destination always comes from the stored listing."""
    item = await _published_or_404(HomeRepository(session), property_id)
    response = RedirectResponse(item.original_listing_url, status_code=302, headers={"Cache-Control": "no-store"})
    agent = request.headers.get("user-agent", "")
    prefetch = "prefetch" in request.headers.get("sec-purpose", "")
    if not agent or ROBOT.search(agent) or prefetch or VISIT_COOKIE in request.cookies:
        return response
    session.add(PropertyClick(property_id=item.id, company_id=item.company_id))
    await session.commit()
    # Scoped to this listing's own path, so it only silences repeats of the same offer.
    response.set_cookie(
        VISIT_COOKIE, "1", max_age=VISIT_WINDOW_SECONDS, path=request.url.path,
        httponly=True, samesite="lax", secure=settings.session_cookie_secure,
    )
    return response
