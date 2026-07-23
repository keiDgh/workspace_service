from pydantic_settings import SettingsConfigDict, BaseSettings
from pydantic import SecretStr
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[4]

class Settings(BaseSettings):
    model_config=SettingsConfigDict(
        env_file=BASE_DIR/".env"
    )

    sync_database_url: str
    async_database_url: str
    app_name: str
    secret_key: SecretStr
    jwt_expire: int
    algorithm: str


settings = Settings()
