from backend.app.modules.properties.repository import PropertyRepository
from backend.app.modules.properties.schemas import PropertyCreate

class PropertyService:
    def __init__(self, repository: PropertyRepository) -> None:
        self.repository = repository

    async def create(self, payload: PropertyCreate, company_id):
        values = payload.model_dump()
        values["state"] = values["state"].upper()
        values["original_listing_url"] = str(values["original_listing_url"])
        if values.get("image_url"):
            values["image_url"] = str(values["image_url"])
        return await self.repository.create(values, company_id)
