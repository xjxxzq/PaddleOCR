from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader, HTTPBasic, HTTPBasicCredentials

from app.core.config import get_settings


api_key_header = APIKeyHeader(name="X-API-KEY", auto_error=False)
http_basic = HTTPBasic(auto_error=False)


def verify_api_key(api_key: Optional[str] = Depends(api_key_header)) -> Optional[str]:
    settings = get_settings()
    if not settings.api_keys:
        return None
    if api_key and api_key in settings.api_keys:
        return api_key
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid or missing API key")


def verify_basic_auth(credentials: Optional[HTTPBasicCredentials] = Depends(http_basic)) -> Optional[str]:
    settings = get_settings()
    if not (settings.basic_auth_user and settings.basic_auth_pass):
        return None
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Basic auth required",
            headers={"WWW-Authenticate": "Basic"},
        )
    if credentials.username == settings.basic_auth_user and credentials.password == settings.basic_auth_pass:
        return credentials.username
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid basic auth credentials",
        headers={"WWW-Authenticate": "Basic"},
    )


def auth_guard(
    api_key: Optional[str] = Depends(api_key_header),
    credentials: Optional[HTTPBasicCredentials] = Depends(http_basic),
) -> Optional[str]:
    settings = get_settings()

    has_api_keys = bool(settings.api_keys)
    has_basic = bool(settings.basic_auth_user and settings.basic_auth_pass)

    if not has_api_keys and not has_basic:
        return None

    if has_api_keys and api_key and api_key in settings.api_keys:
        return "api_key"

    if has_basic and credentials and (
        credentials.username == settings.basic_auth_user and credentials.password == settings.basic_auth_pass
    ):
        return "basic"

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Unauthorized",
        headers={"WWW-Authenticate": "Basic"},
    )
