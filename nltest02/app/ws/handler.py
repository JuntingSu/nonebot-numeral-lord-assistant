from typing import Optional


class ConnectionManager:
    """Stub — manages active WebSocket connections."""

    def __init__(self):
        self.active_connections: dict[int, object] = {}
        self.user_rooms: dict[int, str] = {}
        self.user_status: dict[int, str] = {}  # "online" | "offline"

    def connect(self, user_id: int, websocket: object):
        raise NotImplementedError

    def disconnect(self, user_id: int):
        raise NotImplementedError

    def set_user_room(self, user_id: int, room_id: str):
        raise NotImplementedError

    def remove_user_room(self, user_id: int):
        raise NotImplementedError

    def get_user_room(self, user_id: int) -> Optional[str]:
        raise NotImplementedError

    async def send_to_user(self, user_id: int, message: dict):
        raise NotImplementedError

    async def send_to_room(self, room_id: str, message: dict, exclude: list[int] = None):
        raise NotImplementedError

    async def broadcast(self, message: dict):
        raise NotImplementedError

    def is_online(self, user_id: int) -> bool:
        raise NotImplementedError

    def get_online_users(self) -> list[int]:
        raise NotImplementedError

    async def ping(self, user_id: int) -> bool:
        raise NotImplementedError

    async def handle_disconnect(self, user_id: int):
        raise NotImplementedError

    async def reconnect(self, user_id: int, websocket: object):
        raise NotImplementedError
