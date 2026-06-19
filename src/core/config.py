"""
Application configuration loaded from environment variables.
Centralizes all settings so they are never hardcoded elsewhere in the codebase.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://user:password@db:5432/project_management_db"

    # JWT / Security
    secret_key: str = "supersecretkeythatshouldbemorandominprod"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # App
    app_name: str = "Project Management API"
    seed_db: bool = True

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")


settings = Settings()
