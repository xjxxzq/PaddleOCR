from functools import lru_cache
from typing import List, Optional

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    api_keys: List[str] = []
    basic_auth_user: Optional[str] = None
    basic_auth_pass: Optional[str] = None

    s3_bucket: Optional[str] = None
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_region: Optional[str] = None
    s3_endpoint_url: Optional[str] = None

    page_limit: int = 50
    file_size_limit_mb: int = 50

    model_config = SettingsConfigDict(env_prefix="", case_sensitive=False)

    @field_validator("api_keys", mode="before")
    @classmethod
    def parse_api_keys(cls, v):
        if v is None:
            return []
        if isinstance(v, str):
            parts = [p.strip() for p in v.split(",")]
            return [p for p in parts if p]
        if isinstance(v, list):
            return v
        return []


@lru_cache
def get_settings() -> Settings:
    return Settings()
