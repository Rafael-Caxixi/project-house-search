from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
 app_name: str = "House Search API"
 app_env: str = "development"
 api_v1_prefix: str = "/api/v1"
 database_url: str = "postgresql+asyncpg://house_search:change-me@localhost:5432/house_search"
 cors_origins: str = "http://localhost:5173"
 log_level: str = "INFO"
 session_cookie_secure: bool = False
 session_ttl_days: int = 7
 model_config = SettingsConfigDict(env_file=".env", extra="ignore")
 @property
 def allowed_origins(self) -> list[str]: return [v.strip() for v in self.cors_origins.split(",") if v.strip()]
@lru_cache
def get_settings() -> Settings: return Settings()
settings = get_settings()
