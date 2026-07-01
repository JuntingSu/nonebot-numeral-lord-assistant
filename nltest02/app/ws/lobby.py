class WSLobbyHandler:
    """Stub — handles lobby/room management messages."""

    def __init__(self, room_manager, map_service):
        self.room_manager = room_manager
        self.map_service = map_service

    async def handle_get_room_list(self) -> dict:
        raise NotImplementedError

    async def handle_create_room(self, user_id: int, data: dict) -> dict:
        raise NotImplementedError

    async def handle_join_room(self, user_id: int, username: str, data: dict) -> dict:
        raise NotImplementedError

    async def handle_leave_room(self, user_id: int) -> dict:
        raise NotImplementedError

    async def handle_dismiss_room(self, room_id: str, user_id: int) -> dict:
        raise NotImplementedError

    async def handle_kick_player(self, room_id: str, host_id: int, target_user_id: int) -> dict:
        raise NotImplementedError

    async def handle_get_map_list(self) -> dict:
        raise NotImplementedError

    async def handle_get_map_detail(self, map_id: int) -> dict:
        raise NotImplementedError

    async def handle_select_map(self, room_id: str, user_id: int, map_id: int) -> dict:
        raise NotImplementedError

    async def handle_change_settings(self, room_id: str, user_id: int, data: dict) -> dict:
        raise NotImplementedError
