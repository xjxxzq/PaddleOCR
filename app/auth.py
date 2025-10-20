import os
from typing import List, Optional

from fastapi import Header, HTTPException


def _load_api_keys() -> List[str]:
    keys_env = os.getenv("API_KEYS")
    single_key = os.getenv("API_KEY")
    keys: List[str] = []
    if keys_env:
        keys.extend([k.strip() for k in keys_env.split(",") if k.strip()])
    if single_key:
        keys.append(single_key.strip())
    # De-duplicate
    keys = list(dict.fromkeys(keys))
    return keys


def require_api_key(x_api_key: Optional[str] = Header(default=None, alias="X-API-Key")) -> str:
    keys = _load_api_keys()
    if not keys:
        # If no keys configured, deny all requests
        raise HTTPException(status_code=401, detail="API key required (server has no API keys configured)")
    if not x_api_key:
        raise HTTPException(status_code=401, detail="Missing X-API-Key header")
    if x_api_key not in keys:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key
