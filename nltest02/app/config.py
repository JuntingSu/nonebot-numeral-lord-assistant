import os
from dataclasses import dataclass


@dataclass
class Settings:
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost/numeral_lord"
    JWT_SECRET_KEY: str = "test-secret-key-for-testing-only"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 24
    WS_HEARTBEAT_INTERVAL: int = 30
    WS_HEARTBEAT_TIMEOUT: int = 90
    GAME_END_WAIT_SECONDS: int = 60
    DISCONNECT_KICK_DELAY: int = 60
    MAPS_DIR: str = "maps"
    DEFAULT_MAP_ID: int = 1


settings = Settings()
