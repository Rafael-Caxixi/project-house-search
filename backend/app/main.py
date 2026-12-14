from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.core.config import settings
from backend.app.core.database import engine
from backend.app.modules.properties.router import router as properties_router
from backend.app.modules.auth.router import router as auth_router
from backend.app.modules.favorites.router import router as favorites_router
from backend.app.modules.homes.router import router as homes_router
@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await engine.dispose()
app = FastAPI(title=settings.app_name, version="0.1.0", docs_url="/docs" if settings.app_env == "development" else None, redoc_url=None, lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=True, allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"], allow_headers=["Content-Type", "X-Request-ID", "X-CSRF-Token"])
app.include_router(homes_router, prefix=settings.api_v1_prefix)
app.include_router(properties_router, prefix=settings.api_v1_prefix)
app.include_router(auth_router, prefix=settings.api_v1_prefix)
app.include_router(favorites_router, prefix=settings.api_v1_prefix)
@app.get("/health/live", tags=["health"])
async def liveness(): return {"status": "ok"}
