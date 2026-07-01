from typing import Any, Optional


class GameEngine:
    """Stub — event-driven game engine."""

    def __init__(self, map_data: dict, settings: dict = None):
        self.map_data = map_data
        self.settings = settings or {}
        self.event_queue: list = []
        self.state = None
        self.pending_snapshots: list[int] = []

    async def initialize(self) -> dict:
        raise NotImplementedError

    def push_event(self, event):
        raise NotImplementedError

    async def process_events(self) -> list:
        raise NotImplementedError

    async def handle_move(self, from_coord: int, to_coord: int, seat: int) -> dict:
        raise NotImplementedError

    async def handle_add_point(self, coord: int, amount: int, seat: int) -> dict:
        raise NotImplementedError

    async def handle_switch_phase(self, seat: int) -> dict:
        raise NotImplementedError

    async def handle_surrender(self, seat: int) -> dict:
        raise NotImplementedError

    def get_state(self) -> dict:
        raise NotImplementedError

    def is_game_over(self) -> bool:
        raise NotImplementedError

    def get_winner(self) -> Optional[dict]:
        raise NotImplementedError

    def add_to_pending_snapshot(self, user_id: int):
        raise NotImplementedError

    def get_and_clear_pending(self) -> list[int]:
        raise NotImplementedError

    def update_player_stats(self):
        raise NotImplementedError

    def to_snapshot_state(self) -> dict:
        raise NotImplementedError
