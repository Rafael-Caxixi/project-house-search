from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import delete, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.core.database import get_session
from backend.app.modules.auth.dependencies import get_current_user, require_csrf
from backend.app.modules.auth.models import User
from backend.app.modules.favorites.models import Favorite
from backend.app.modules.homes.repository import HOME_KEY, HomeRepository
from backend.app.modules.homes.schemas import HomeSummary, to_summary
from backend.app.modules.properties.models import Property

router = APIRouter(prefix="/favorites", tags=["favorites"])

class FavoriteRead(BaseModel):
    id: UUID
    # As it was when saved, to recognize a home that is no longer available.
    title: str
    home: HomeSummary | None

@router.get("", response_model=list[FavoriteRead])
async def list_favorites(user: User = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    favorites = list(await session.scalars(
        select(Favorite).where(Favorite.user_id == user.id).order_by(Favorite.created_at.desc(), Favorite.id)
    ))
    # The saved listing may have changed group since, so its current key comes first.
    saved_ids = [item.property_id for item in favorites if item.property_id]
    rows = await session.execute(select(Property.id, HOME_KEY).where(Property.id.in_(saved_ids)))
    current = {property_id: key for property_id, key in rows}
    keys = {item.id: (current.get(item.property_id), item.home_key) for item in favorites}
    homes = await HomeRepository(session).by_keys({key for pair in keys.values() for key in pair if key})

    result: list[FavoriteRead] = []
    shown: set[str] = set()
    for item in favorites:
        home = next((homes[key] for key in keys[item.id] if key in homes), None)
        if home is not None:
            if home["home_key"] in shown:
                continue
            shown.add(home["home_key"])
        result.append(FavoriteRead(id=item.id, title=item.title, home=to_summary(home) if home else None))
    return result

@router.post("/{property_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_csrf)])
async def add_favorite(
    property_id: UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    item = await HomeRepository(session).get_published(property_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Published property not found")
    session.add(Favorite(
        user_id=user.id, property_id=item.id, home_key=item.match_key or str(item.id), title=item.title,
    ))
    try:
        await session.commit()
    except IntegrityError:
        # Already saved, through this offer or another one of the same home.
        await session.rollback()

@router.delete("/entries/{favorite_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_csrf)])
async def remove_favorite_entry(
    favorite_id: UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    await session.execute(delete(Favorite).where(Favorite.user_id == user.id, Favorite.id == favorite_id))
    await session.commit()

@router.delete("/{property_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_csrf)])
async def remove_favorite(
    property_id: UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Removes the whole home, whichever of its offers was saved."""
    key = select(HOME_KEY).where(Property.id == property_id).scalar_subquery()
    same_home = select(Property.id).where(HOME_KEY == key)
    await session.execute(
        delete(Favorite)
        .where(Favorite.user_id == user.id, or_(Favorite.home_key == key, Favorite.property_id.in_(same_home)))
        .execution_options(synchronize_session=False)
    )
    await session.commit()
