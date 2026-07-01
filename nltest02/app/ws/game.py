class WSGameHandler:
    """Stub — handles in-game operation messages."""

    def __init__(self, room_manager, connection_manager):
        self.room_manager = room_manager
        self.connection_manager = connection_manager

    async def handle_move(self, user_id: int, data: dict) -> dict:
        raise NotImplementedError

    async def handle_add_point(self, user_id: int, data: dict) -> dict:
        raise NotImplementedError

    async def handle_switch_phase(self, user_id: int) -> dict:
        raise NotImplementedError

    async def handle_surrender(self, user_id: int) -> dict:
        raise NotImplementedError

    async def handle_ready(self, user_id: int, ready: bool) -> dict:
        raise NotImplementedError

    async def handle_select_force(self, user_id: int, seat: int) -> dict:
        raise NotImplementedError

    async def handle_start_game(self, user_id: int) -> dict:
        raise NotImplementedError

    async def handle_chat(self, user_id: int, message: str) -> dict:
        raise NotImplementedError

    async def handle_ping(self) -> dict:
        raise NotImplementedError
