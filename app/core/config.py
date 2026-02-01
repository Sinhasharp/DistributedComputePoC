from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    ROLE: Literal["GATEWAY", "WORKER"] = "WORKER"  # Default to WORKER if not set
    NODE_ID: str = "worker-default"
    
    # Gateway specific config
    WORKER_NODES: str = ""  # Comma-separated URLs, e.g., "http://worker-1:8000,http://worker-2:8000" 

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

@lru_cache
def get_settings():
    return Settings()
