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
from typing import Optional


class ConnectionManager:
    """管理活跃的 WebSocket 连接。"""

    def __init__(self):
        self.active_connections: dict[int, object] = {}
        self.user_rooms: dict[int, str] = {}
        self.user_status: dict[int, str] = {}

    async def connect(self, user_id: int, websocket: object):
        if user_id in self.active_connections:
            old = self.active_connections[user_id]
            if hasattr(old, 'close'):
                await old.close()
        self.active_connections[user_id] = websocket
        self.user_status[user_id] = 'online'

    async def disconnect(self, user_id: int):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        self.user_status[user_id] = 'offline'

    def set_user_room(self, user_id: int, room_id: str):
        self.user_rooms[user_id] = room_id

    def remove_user_room(self, user_id: int):
        self.user_rooms.pop(user_id, None)

    def get_user_room(self, user_id: int) -> Optional[str]:
        return self.user_rooms.get(user_id)

    async def send_to_user(self, user_id: int, message: dict):
        ws = self.active_connections.get(user_id)
        if ws and hasattr(ws, 'send_json'):
            await ws.send_json(message)

    async def send_to_room(self, room_id: str, message: dict, exclude: list[int] = None):
        if exclude is None:
            exclude = []
        for uid, rid in list(self.user_rooms.items()):
            if rid == room_id and uid not in exclude:
                await self.send_to_user(uid, message)

    async def broadcast(self, message: dict):
        for uid in list(self.active_connections.keys()):
            await self.send_to_user(uid, message)

    def is_online(self, user_id: int) -> bool:
        return self.user_status.get(user_id) == 'online' or user_id in self.active_connections

    def get_online_users(self) -> list[int]:
        return list(self.active_connections.keys())

    async def ping(self, user_id: int) -> bool:
        ws = self.active_connections.get(user_id)
        if ws and hasattr(ws, 'send_json'):
            await ws.send_json({"action": "pong"})
            return True
        return False

    async def handle_disconnect(self, user_id: int):
        self.user_rooms.pop(user_id, None)
        await self.disconnect(user_id)

    async def reconnect(self, user_id: int, websocket: object):
        await self.connect(user_id, websocket)
