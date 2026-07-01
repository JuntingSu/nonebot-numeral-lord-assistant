from dataclasses import dataclass
from typing import Optional


class AuthService:
    """Stub — registration, login, JWT token management."""

    async def register(self, username: str, password: str) -> dict:
        raise NotImplementedError

    async def login(self, username: str, password: str) -> Optional[dict]:
        raise NotImplementedError

    async def verify_token(self, token: str) -> Optional[dict]:
        raise NotImplementedError

    def create_token(self, user_id: int) -> str:
        raise NotImplementedError

    def hash_password(self, password: str) -> str:
        raise NotImplementedError

    def verify_password(self, password: str, hashed: str) -> bool:
        raise NotImplementedError

    async def get_user_by_id(self, user_id: int) -> Optional[dict]:
        raise NotImplementedError
