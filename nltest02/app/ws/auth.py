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
