from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Any


class RoomStatus(Enum):
    WAITING = "waiting"
    PLAYING = "playing"


class PlayerState(Enum):
    UNREADY = "unready"
    READY = "ready"
    OFFLINE = "offline"
    SPECTATING = "spectating"


@dataclass
class RoomPlayer:
    user_id: int
    username: str
    seat: Optional[int] = None
    state: PlayerState = PlayerState.UNREADY
    is_host: bool = False
    joined_at: float = 0.0


@dataclass
class TimeSettings:
    step_time: int = 30
    game_time: int = 600
    additional_time: int = 5


@dataclass
class Room:
    id: str
    name: str
    host: int
    password_hash: Optional[str] = None
    allow_spectate: bool = True
    fog_mode: bool = False
    random_spawn: bool = False
    map_id: int = 1
    map_data: dict = field(default_factory=dict)
    time_settings: TimeSettings = field(default_factory=TimeSettings)
    status: RoomStatus = RoomStatus.WAITING
    players: list = field(default_factory=list)
    spectators: list = field(default_factory=list)
    game_instance: Any = None


class RoomManager:
    """Stub — manages all rooms in memory."""

    def __init__(self):
        self.rooms: dict[str, Room] = {}
        self.user_to_room: dict[int, str] = {}

    def create_room(self, name: str, host_id: int, **kwargs) -> Room:
        raise NotImplementedError

    def join_room(self, room_id: str, user_id: int, username: str, password: str = "", as_spectator: bool = False) -> Room:
        raise NotImplementedError

    def leave_room(self, user_id: int) -> Room:
        raise NotImplementedError

    def dismiss_room(self, room_id: str, user_id: int):
        raise NotImplementedError

    def kick_player(self, room_id: str, host_id: int, target_user_id: int):
        raise NotImplementedError

    def get_room_list(self) -> list[dict]:
        raise NotImplementedError

    def get_room_by_user(self, user_id: int) -> Optional[Room]:
        raise NotImplementedError

    def get_room(self, room_id: str) -> Optional[Room]:
        raise NotImplementedError

    def set_player_state(self, user_id: int, ready: bool):
        raise NotImplementedError

    def select_force(self, user_id: int, seat: int) -> bool:
        raise NotImplementedError

    def change_settings(self, room_id: str, host_id: int, **kwargs):
        raise NotImplementedError

    def destroy_room(self, room_id: str):
        raise NotImplementedError

    def transfer_host(self, room_id: str):
        raise NotImplementedError

    def can_start_game(self, room_id: str) -> tuple[bool, str]:
        raise NotImplementedError
