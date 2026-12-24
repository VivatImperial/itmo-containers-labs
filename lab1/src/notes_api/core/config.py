from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="NOTES_", extra="ignore")

    data_dir: Path = Path("/app/data")
    app_title: str = "Notes API"


settings = Settings()
