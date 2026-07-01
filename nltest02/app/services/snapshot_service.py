from typing import Any, Optional


class SnapshotService:
    """Stub — game snapshot CRUD."""

    async def save_snapshot(self, room_id: str, round: int, current_seat: int, game_state: dict) -> int:
        raise NotImplementedError

    async def get_latest_snapshot(self, room_id: str) -> Optional[dict]:
        raise NotImplementedError


class WaitingSnapshotQueue:
    """Stub — pending snapshot delivery queue."""

    def __init__(self):
        self.pending_snapshots: dict[str, list[int]] = {}

    def add_player(self, room_id: str, user_id: int):
        raise NotImplementedError

    def remove_player(self, room_id: str, user_id: int):
        raise NotImplementedError

    def get_pending(self, room_id: str) -> list[int]:
        raise NotImplementedError

    def clear_room(self, room_id: str):
        raise NotImplementedError
