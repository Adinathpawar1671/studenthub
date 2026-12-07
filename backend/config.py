import os
import secrets
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "StudentHub — Fergusson College (Autonomous), Pune"
    API_V1_STR: str = "/api"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./studenthub.db")
    JWT_SECRET: str = secrets.token_urlsafe(48)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ENVIRONMENT: str = "development"
    DEMO_SEED: bool = False
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    @model_validator(mode="after")
    def validate_production(self):
        if self.ENVIRONMENT == "production":
            if self.DEMO_SEED or "JWT_SECRET" not in self.model_fields_set or len(self.JWT_SECRET) < 32:
                raise ValueError("Production requires an explicit strong JWT_SECRET and disabled demo seeding")
            if self.DATABASE_URL.startswith("sqlite"):
                raise ValueError("Production requires PostgreSQL")
        return self
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "uploads")

    model_config = SettingsConfigDict(case_sensitive=True, env_file=".env", extra="ignore")

settings = Settings()
