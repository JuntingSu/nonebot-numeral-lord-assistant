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
class WSLobbyHandler:
    def __init__(self, room_manager, map_service):
        self.rm = room_manager
        self.ms = map_service

    async def handle_get_room_list(self) -> dict:
        rooms = self.rm.get_room_list()
        return {"success": True, "data": {"rooms": rooms}}

    async def handle_create_room(self, user_id: int, data: dict) -> dict:
        room = self.rm.create_room(name=data.get("name", "Room"), host_id=user_id, **data)
        return {"success": True, "data": {"roomId": room.id}}

    async def handle_join_room(self, user_id: int, username: str, data: dict) -> dict:
        try:
            room = self.rm.join_room(data["roomId"], user_id, username,
                                     password=data.get("password", ""),
                                     as_spectator=data.get("asSpectator", False))
            return {"success": True, "data": {"roomId": room.id}}
        except (KeyError, ValueError, RuntimeError) as e:
            return {"success": False, "data": {"message": str(e)}}

    async def handle_leave_room(self, user_id: int) -> dict:
        try:
            self.rm.leave_room(user_id)
            return {"success": True, "data": {}}
        except KeyError as e:
            return {"success": False, "data": {"code": "NOT_IN_ROOM", "message": str(e)}}

    async def handle_dismiss_room(self, room_id: str, user_id: int) -> dict:
        try:
            self.rm.dismiss_room(room_id, user_id)
            return {"success": True, "data": {}}
        except (KeyError, RuntimeError) as e:
            return {"success": False, "data": {"message": str(e)}}

    async def handle_kick_player(self, room_id: str, host_id: int, target_user_id: int) -> dict:
        try:
            self.rm.kick_player(room_id, host_id, target_user_id)
            return {"success": True, "data": {}}
        except (KeyError, ValueError, RuntimeError) as e:
            return {"success": False, "data": {"message": str(e)}}

    async def handle_get_map_list(self) -> dict:
        maps = await self.ms.get_map_list()
        return {"success": True, "data": {"maps": maps}}

    async def handle_get_map_detail(self, map_id: int) -> dict:
        detail = await self.ms.get_map_detail(map_id)
        if detail:
            return {"success": True, "data": detail}
        return {"success": False, "data": {"code": "MAP_NOT_FOUND", "message": "地图不存在"}}

    async def handle_select_map(self, room_id: str, user_id: int, map_id: int) -> dict:
        detail = await self.ms.get_map_detail(map_id)
        if not detail:
            return {"success": False, "data": {"code": "MAP_NOT_FOUND", "message": "地图不存在"}}
        try:
            self.rm.change_settings(room_id, user_id, map_id=map_id)
            return {"success": True, "data": {}}
        except (KeyError, RuntimeError) as e:
            return {"success": False, "data": {"message": str(e)}}

    async def handle_change_settings(self, room_id: str, user_id: int, data: dict) -> dict:
        try:
            self.rm.change_settings(room_id, user_id, **data)
            return {"success": True, "data": {}}
        except (KeyError, RuntimeError) as e:
            return {"success": False, "data": {"message": str(e)}}
class WSLobbyHandler:
    def __init__(self, room_manager, map_service):
        self.rm = room_manager
        self.ms = map_service

    async def handle_get_room_list(self) -> dict:
        rooms = self.rm.get_room_list()
        return {"success": True, "data": {"rooms": rooms}}

    async def handle_create_room(self, user_id: int, data: dict) -> dict:
        # Exclude 'name' from **data to avoid duplicate keyword argument
        data_copy = dict(data)
        data_copy.pop("name", None)
        room = self.rm.create_room(name=data.get("name", "Room"), host_id=user_id, **data_copy)
        return {"success": True, "data": {"roomId": room.id}}

    async def handle_join_room(self, user_id: int, username: str, data: dict) -> dict:
        try:
            room = self.rm.join_room(data["roomId"], user_id, username,
                                     password=data.get("password", ""),
                                     as_spectator=data.get("asSpectator", False))
            return {"success": True, "data": {"roomId": room.id}}
        except (KeyError, ValueError, RuntimeError) as e:
            return {"success": False, "data": {"message": str(e)}}

    async def handle_leave_room(self, user_id: int) -> dict:
        try:
            self.rm.leave_room(user_id)
            return {"success": True, "data": {}}
        except KeyError as e:
            return {"success": False, "data": {"code": "NOT_IN_ROOM", "message": str(e)}}

    async def handle_dismiss_room(self, room_id: str, user_id: int) -> dict:
        try:
            self.rm.dismiss_room(room_id, user_id)
            return {"success": True, "data": {}}
        except (KeyError, RuntimeError) as e:
            return {"success": False, "data": {"message": str(e)}}

    async def handle_kick_player(self, room_id: str, host_id: int, target_user_id: int) -> dict:
        try:
            self.rm.kick_player(room_id, host_id, target_user_id)
            return {"success": True, "data": {}}
        except (KeyError, ValueError, RuntimeError) as e:
            return {"success": False, "data": {"message": str(e)}}

    async def handle_get_map_list(self) -> dict:
        maps = await self.ms.get_map_list()
        return {"success": True, "data": {"maps": maps}}

    async def handle_get_map_detail(self, map_id: int) -> dict:
        detail = await self.ms.get_map_detail(map_id)
        if detail:
            return {"success": True, "data": detail}
        return {"success": False, "data": {"code": "MAP_NOT_FOUND", "message": "地图不存在"}}

    async def handle_select_map(self, room_id: str, user_id: int, map_id: int) -> dict:
        detail = await self.ms.get_map_detail(map_id)
        if not detail:
            return {"success": False, "data": {"code": "MAP_NOT_FOUND", "message": "地图不存在"}}
        try:
            self.rm.change_settings(room_id, user_id, map_id=map_id)
            return {"success": True, "data": {}}
        except (KeyError, RuntimeError) as e:
            return {"success": False, "data": {"message": str(e)}}

    async def handle_change_settings(self, room_id: str, user_id: int, data: dict) -> dict:
        try:
            self.rm.change_settings(room_id, user_id, **data)
            return {"success": True, "data": {}}
        except (KeyError, RuntimeError) as e:
            return {"success": False, "data": {"message": str(e)}}
