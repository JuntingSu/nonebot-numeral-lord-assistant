from typing import Optional


class WSAuthHandler:
    """Stub — handles WebSocket authentication messages."""

    def __init__(self, auth_service, connection_manager):
        self.auth_service = auth_service
        self.connection_manager = connection_manager

    async def handle_register(self, data: dict) -> dict:
        raise NotImplementedError

    async def handle_login(self, data: dict, websocket: object) -> Optional[dict]:
        raise NotImplementedError

    async def authenticate(self, token: str) -> Optional[dict]:
        raise NotImplementedError
from typing import Optional


class WSAuthHandler:
    def __init__(self, auth_service, connection_manager):
        self.auth_service = auth_service
        self.connection_manager = connection_manager

    async def handle_register(self, data: dict) -> dict:
        return await self.auth_service.register(
            username=data.get("username", ""),
            password=data.get("password", ""),
        )

    async def handle_login(self, data: dict, websocket: object) -> Optional[dict]:
        result = await self.auth_service.login(
            username=data.get("username", ""),
            password=data.get("password", ""),
        )
        if result and result.get("success"):
            uid = result["data"]["user"]["id"]
            await self.connection_manager.connect(uid, websocket)
        return result

    async def authenticate(self, token: str) -> Optional[dict]:
        if not token:
            return None
        return await self.auth_service.verify_token(token)
