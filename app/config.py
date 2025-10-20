import os
from typing import Optional


def get_bool_env(name: str, default: bool = False) -> bool:
    v = os.getenv(name)
    if v is None:
        return default
    return v.strip().lower() in {"1", "true", "yes", "y", "on"}


def int_from_env(name: str, default: int) -> int:
    v = os.getenv(name)
    if not v:
        return default
    try:
        return int(v)
    except Exception:
        return default


MAX_IMAGES_PER_REQUEST = int_from_env("MAX_IMAGES_PER_REQUEST", 10)
MAX_IMAGE_SIZE_MB = int_from_env("MAX_IMAGE_SIZE_MB", 5)

# Enable internal mock OCR implementation for testing environments
USE_MOCK_OCR = get_bool_env("MOCK_OCR", False)
