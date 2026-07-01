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
class WSGameHandler:
    def __init__(self, room_manager, connection_manager):
        self.rm = room_manager
        self.cm = connection_manager

    async def handle_move(self, user_id: int, data: dict) -> dict:
        raise NotImplementedError

    async def handle_add_point(self, user_id: int, data: dict) -> dict:
        raise NotImplementedError

    async def handle_switch_phase(self, user_id: int) -> dict:
        raise NotImplementedError

    async def handle_surrender(self, user_id: int) -> dict:
        raise NotImplementedError

    async def handle_ready(self, user_id: int, ready: bool) -> dict:
        try:
            self.rm.set_player_state(user_id, ready)
            return {"success": True, "data": {}}
        except (KeyError, ValueError) as e:
            return {"success": False, "data": {"message": str(e)}}

    async def handle_select_force(self, user_id: int, seat: int) -> dict:
        try:
            self.rm.select_force(user_id, seat)
            return {"success": True, "data": {}}
        except (KeyError, ValueError, RuntimeError) as e:
            return {"success": False, "data": {"message": str(e)}}

    async def handle_start_game(self, user_id: int) -> dict:
        try:
            room = self.rm.get_room_by_user(user_id)
            if not room:
                return {"success": False, "data": {"code": "NOT_IN_ROOM", "message": "不在房间中"}}
            self.rm.start_game(room.id, user_id)
            return {"success": True, "data": {"roomId": room.id}}
        except (KeyError, RuntimeError) as e:
            return {"success": False, "data": {"message": str(e)}}

    async def handle_chat(self, user_id: int, message: str) -> dict:
        try:
            room = self.rm.get_room_by_user(user_id)
            if not room:
                return {"success": False, "data": {"code": "NOT_IN_ROOM", "message": "不在房间中"}}
            msg = self.rm.send_chat(room.id, user_id, message)
            return {"success": True, "data": {"message": msg}}
        except (KeyError, ValueError) as e:
            return {"success": False, "data": {"message": str(e)}}

    async def handle_ping(self) -> dict:
        return {"action": "pong"}

    async def handle_handle(self, action: str, user_id: int, data: dict) -> dict:
        raise ValueError(f"未知操作: {action}")
