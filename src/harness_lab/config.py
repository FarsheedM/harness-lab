"""Settings read from the environment (see .env.example)."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    base_url: str = os.environ.get("HL_BASE_URL", "http://host.docker.internal:8080/v1")
    api_key_env: str = "LOCAL_KEY"
    main_model: str = os.environ.get("HL_MAIN_MODEL", "qwen3.8-flash-next")
    small_model: str = os.environ.get("HL_SMALL_MODEL", "qwen3.8-27b")
    pi_version: str = os.environ.get("HL_PI_VERSION", "0.85.1")


settings = Settings()
