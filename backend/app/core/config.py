from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    app_name: str = "CFDI Manager API"
    debug: bool = False

    # Database
    database_url: str = ""

    # Clerk
    clerk_secret_key: str = ""
    clerk_publishable_key: str = ""

    # Encryption
    ciec_encryption_key: str = ""

    # Cloudflare R2
    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket_name: str = ""
    r2_endpoint_url: str = ""

    # Taxo API
    taxo_api_url: str = ""
    taxo_api_key: str = ""

    model_config = {"env_file": ".env", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
