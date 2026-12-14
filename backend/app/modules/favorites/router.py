from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.core.database import get_session
from backend.app.modules.auth.dependencies import get_current_user, require_csrf
from backend.app.modules.auth.models import User
from backend.app.modules.favorites.models import Favorite
from backend.app.modules.properties.models import ModerationStatus, Property

router = APIRouter(prefix="/favorites", tags=["favorites"])

@router.get("", response_model=list[UUID])
async def list_favorites(user: User = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    result = await session.scalars(select(Favorite.property_id).where(Favorite.user_id == user.id).order_by(Favorite.created_at.desc()))
    return list(result.all())

@router.post("/{property_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_csrf)])
async def add_favorite(
    property_id: UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    property_item = await session.scalar(
        select(Property).where(
            Property.id == property_id,
            Property.is_published.is_(True),
            Property.moderation_status == ModerationStatus.APPROVED,
        )
    )
    if property_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Published property not found")
    existing = await session.scalar(select(Favorite.id).where(Favorite.user_id == user.id, Favorite.property_id == property_id))
    if existing:
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    session.add(Favorite(user_id=user.id, property_id=property_id))
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.delete("/{property_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_csrf)])
async def remove_favorite(
    property_id: UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    await session.execute(delete(Favorite).where(Favorite.user_id == user.id, Favorite.property_id == property_id))
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
