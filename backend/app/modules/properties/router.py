from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.core.database import get_session
from backend.app.modules.properties.repository import PropertyRepository
from backend.app.modules.properties.schemas import PropertyRead
router = APIRouter(prefix="/properties", tags=["properties"])
@router.get("", response_model=list[PropertyRead])
async def search_properties(listing_type: str | None = Query(default=None, pattern="^(sale|rent)$"), state: str | None = Query(default=None, min_length=2, max_length=2), city: str | None = None, neighborhood: str | None = None, min_price: float | None = Query(default=None, ge=0), max_price: float | None = Query(default=None, ge=0), bedrooms: int | None = Query(default=None, ge=0, le=50), offset: int = Query(default=0, ge=0), limit: int = Query(default=20, ge=1, le=100), session: AsyncSession = Depends(get_session)):
 return await PropertyRepository(session).search(listing_type=listing_type,state=state,city=city,neighborhood=neighborhood,min_price=min_price,max_price=max_price,bedrooms=bedrooms,offset=offset,limit=limit)
