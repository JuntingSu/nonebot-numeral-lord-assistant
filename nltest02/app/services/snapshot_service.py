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
from typing import Optional, Any


class SnapshotService:
    _snapshots: dict[str, list[dict]] = {}
    _next_id: int = 1

    async def save_snapshot(self, room_id: str, round: int, current_seat: int, game_state: dict) -> int:
        sid = self._next_id
        self._next_id += 1
        snap = {"id": sid, "room_id": room_id, "round": round,
                "current_seat": current_seat, "game_state": game_state}
        if room_id not in self._snapshots:
            self._snapshots[room_id] = []
        self._snapshots[room_id].append(snap)
        return sid

    async def get_latest_snapshot(self, room_id: str) -> Optional[dict]:
        snaps = self._snapshots.get(room_id, [])
        if not snaps:
            return None
        return max(snaps, key=lambda s: (s["round"], s["id"]))


class WaitingSnapshotQueue:
    def __init__(self):
        self.pending_snapshots: dict[str, list[int]] = {}

    def add_player(self, room_id: str, user_id: int):
        if room_id not in self.pending_snapshots:
            self.pending_snapshots[room_id] = []
        if user_id not in self.pending_snapshots[room_id]:
            self.pending_snapshots[room_id].append(user_id)

    def remove_player(self, room_id: str, user_id: int):
        if room_id in self.pending_snapshots:
            self.pending_snapshots[room_id] = [u for u in self.pending_snapshots[room_id] if u != user_id]

    def get_pending(self, room_id: str) -> list[int]:
        return self.pending_snapshots.get(room_id, [])

    def clear_room(self, room_id: str):
        if room_id in self.pending_snapshots:
            del self.pending_snapshots[room_id]
        else:
            pass  # no-op
