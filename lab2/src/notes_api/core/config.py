from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    app_title: str = "Notes API"
    database_url: str = "postgresql+asyncpg://notes:notes@db:5432/notes"


settings = Settings()
