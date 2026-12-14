from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.core.database import get_session
from backend.app.modules.auth.dependencies import get_current_user, require_admin, require_csrf
from backend.app.modules.auth.models import User
from backend.app.modules.properties.models import ModerationStatus, Property
from backend.app.modules.properties.repository import PropertyRepository
from backend.app.modules.properties.schemas import ModerationUpdate, PropertyCreate, PropertyRead
from backend.app.modules.properties.service import PropertyService

router = APIRouter(prefix="/properties", tags=["properties"])

@router.get("", response_model=list[PropertyRead])
async def search_properties(
    listing_type: str | None = Query(default=None, pattern="^(sale|rent)$"),
    state: str | None = Query(default=None, min_length=2, max_length=2),
    city: str | None = None,
    neighborhood: str | None = None,
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    bedrooms: int | None = Query(default=None, ge=0, le=50),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_session),
):
    return await PropertyRepository(session).search(
        listing_type=listing_type, state=state, city=city, neighborhood=neighborhood,
        min_price=min_price, max_price=max_price, bedrooms=bedrooms, offset=offset, limit=limit,
    )

@router.get("/mine", response_model=list[PropertyRead])
async def list_my_company_properties(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    if user.account_type != "company" or user.company_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="A company account is required")
    return await PropertyRepository(session).list_by_company(user.company_id, offset=offset, limit=limit)

@router.get("/moderation/pending", response_model=list[PropertyRead])
async def list_pending_properties(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    admin: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    return await PropertyRepository(session).list_pending(offset=offset, limit=limit)

@router.post("", response_model=PropertyRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_csrf)])
async def create_property(
    payload: PropertyCreate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    if user.account_type != "company" or user.company_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="A company account is required")
    return await PropertyService(PropertyRepository(session)).create(payload, user.company_id)

@router.patch("/{property_id}/moderation", response_model=PropertyRead, dependencies=[Depends(require_csrf)])
async def moderate_property(
    property_id: UUID,
    payload: ModerationUpdate,
    admin: User = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    property_item = await session.get(Property, property_id)
    if property_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found")
    property_item.moderation_status = ModerationStatus(payload.status)
    property_item.is_published = payload.status == "approved"
    await session.commit()
    await session.refresh(property_item)
    return property_item
