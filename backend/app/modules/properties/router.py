from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.core.database import get_session
from backend.app.modules.auth.dependencies import get_current_user, require_admin, require_csrf
from backend.app.modules.auth.models import User
from backend.app.modules.properties.repository import PropertyRepository
from backend.app.modules.properties.schemas import (
    MatchingOffer, ModerationUpdate, OwnProperty, OwnPropertyPage, PendingProperty, PendingPropertyPage,
    PropertyCreate, PropertyRead,
)
from backend.app.modules.properties.service import PropertyService, StaleReviewError, address_key

router = APIRouter(prefix="/properties", tags=["properties"])

NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found")

async def require_company(user: User = Depends(get_current_user)) -> UUID:
    """The signed-in user's company. Every company route is scoped to it."""
    if user.account_type != "company" or user.company_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="A company account is required")
    return user.company_id

def get_repository(session: AsyncSession = Depends(get_session)) -> PropertyRepository:
    return PropertyRepository(session)

def _read(item) -> dict:
    return PropertyRead.model_validate(item).model_dump()

@router.get("/mine", response_model=OwnPropertyPage)
async def list_my_company_properties(
    page: int = Query(default=1, ge=1, le=10000),
    page_size: int = Query(default=20, ge=1, le=100),
    company_id: UUID = Depends(require_company),
    repository: PropertyRepository = Depends(get_repository),
):
    rows, total = await repository.list_by_company(company_id, offset=(page - 1) * page_size, limit=page_size)
    items = [OwnProperty(**_read(item), clicks_30d=clicks) for item, clicks in rows]
    return OwnPropertyPage(items=items, total=total, page=page, page_size=page_size)

@router.get("/mine/{property_id}", response_model=PropertyRead)
async def get_my_company_property(
    property_id: UUID,
    company_id: UUID = Depends(require_company),
    repository: PropertyRepository = Depends(get_repository),
):
    item = await repository.get_own(property_id, company_id)
    if item is None:
        raise NOT_FOUND
    return item

@router.get("/moderation/pending", response_model=PendingPropertyPage, dependencies=[Depends(require_admin)])
async def list_pending_properties(
    limit: int = Query(default=20, ge=1, le=100),
    repository: PropertyRepository = Depends(get_repository),
):
    rows, total = await repository.list_pending(limit=limit)
    keys = {item.id: address_key(item) for item, _ in rows}
    published = await repository.published_with_keys({key for key in keys.values() if key})
    items = [
        PendingProperty(
            **_read(item), company_name=company_name, keep_separate=item.keep_separate,
            matches=[
                MatchingOffer(id=other.id, title=other.title, company_name=name, price_brl=other.price_brl)
                for other, name in published.get(keys[item.id] or "", [])
            ],
        )
        for item, company_name in rows
    ]
    return PendingPropertyPage(items=items, total=total)

@router.post("", response_model=PropertyRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_csrf)])
async def create_property(
    payload: PropertyCreate,
    company_id: UUID = Depends(require_company),
    repository: PropertyRepository = Depends(get_repository),
):
    return await PropertyService(repository).create(payload, company_id)

@router.put("/{property_id}", response_model=PropertyRead, dependencies=[Depends(require_csrf)])
async def update_property(
    property_id: UUID,
    payload: PropertyCreate,
    company_id: UUID = Depends(require_company),
    repository: PropertyRepository = Depends(get_repository),
):
    item = await PropertyService(repository).update(property_id, payload, company_id)
    if item is None:
        raise NOT_FOUND
    return item

@router.delete("/{property_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_csrf)])
async def delete_property(
    property_id: UUID,
    company_id: UUID = Depends(require_company),
    repository: PropertyRepository = Depends(get_repository),
):
    item = await repository.get_for_update(property_id, company_id)
    if item is None:
        raise NOT_FOUND
    await repository.delete(item)

@router.patch("/{property_id}/moderation", response_model=PropertyRead, dependencies=[Depends(require_csrf), Depends(require_admin)])
async def moderate_property(
    property_id: UUID,
    payload: ModerationUpdate,
    repository: PropertyRepository = Depends(get_repository),
):
    try:
        item = await PropertyService(repository).moderate(property_id, payload)
    except StaleReviewError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="The listing changed since it was opened")
    if item is None:
        raise NOT_FOUND
    return item
