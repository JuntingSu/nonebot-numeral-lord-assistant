import time, uuid, bcrypt
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Any

class RoomStatus(Enum): WAITING = "waiting"; PLAYING = "playing"
class PlayerState(Enum): UNREADY = "unready"; READY = "ready"; OFFLINE = "offline"; SPECTATING = "spectating"

@dataclass
class RoomPlayer:
    user_id: int; username: str; seat: Optional[int] = None
    state: PlayerState = PlayerState.UNREADY; is_host: bool = False; joined_at: float = 0.0

@dataclass
class TimeSettings: step_time: int = 30; game_time: int = 600; additional_time: int = 5

@dataclass
class Room:
    id: str; name: str; host: int; password_hash: Optional[str] = None
    allow_spectate: bool = True; fog_mode: bool = False; random_spawn: bool = False
    map_id: int = 1; map_data: dict = field(default_factory=dict)
    time_settings: TimeSettings = field(default_factory=TimeSettings)
    status: RoomStatus = RoomStatus.WAITING; players: list = field(default_factory=list)
    spectators: list = field(default_factory=list); game_instance: Any = None

class RoomManager:
    def __init__(self):
        self.rooms: dict[str, Room] = {}; self.user_to_room: dict[int, str] = {}

    def _get_max_players(self, room: Room) -> int:
        if room.map_data and "player_num" in room.map_data: return room.map_data["player_num"]
        return 4

    def create_room(self, name: str, host_id: int, **kwargs) -> Room:
        room_id = str(uuid.uuid4())[:8]; pwd = kwargs.get("password", "")
        pwd_hash = bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode() if pwd else None
        ts = kwargs.get("time_settings", {})
        room = Room(id=room_id, name=name, host=host_id, password_hash=pwd_hash,
            allow_spectate=kwargs.get("allow_spectate", True), fog_mode=kwargs.get("fog_mode", False),
            random_spawn=kwargs.get("random_spawn", False), map_id=kwargs.get("map_id", 1),
            time_settings=TimeSettings(step_time=ts.get("step_time",30), game_time=ts.get("game_time",600), additional_time=ts.get("additional_time",5)))
        room.players.append(RoomPlayer(user_id=host_id, username=kwargs.get("host_username",f"P{host_id}"), is_host=True, joined_at=time.time()))
        self.rooms[room_id] = room; self.user_to_room[host_id] = room_id; return room

    def join_room(self, room_id: str, user_id: int, username: str, password: str = "", as_spectator: bool = False) -> Room:
        if room_id not in self.rooms: raise KeyError("房间不存在")
        room = self.rooms[room_id]
        if user_id in self.user_to_room and self.user_to_room[user_id] == room_id: raise ValueError("已在房间中")
        if room.status == RoomStatus.PLAYING and not as_spectator: raise RuntimeError("游戏进行中，只允许观战者加入")
        if room.password_hash and not bcrypt.checkpw(password.encode(), room.password_hash.encode()): raise ValueError("密码错误")
        if as_spectator:
            room.spectators.append(RoomPlayer(user_id=user_id, username=username, state=PlayerState.SPECTATING, joined_at=time.time()))
            self.user_to_room[user_id] = room_id; return room
        if len(room.players) >= self._get_max_players(room): raise RuntimeError("房间已满")
        room.players.append(RoomPlayer(user_id=user_id, username=username, joined_at=time.time()))
        self.user_to_room[user_id] = room_id; return room

    def leave_room(self, user_id: int) -> Room:
        if user_id not in self.user_to_room: raise KeyError("不在房间中")
        room_id = self.user_to_room[user_id]; room = self.rooms[room_id]
        room.players = [p for p in room.players if p.user_id != user_id]
        room.spectators = [s for s in room.spectators if s.user_id != user_id]
        del self.user_to_room[user_id]
        if not room.players: self.destroy_room(room_id)
        elif room.host == user_id: self.transfer_host(room_id)
        return self.rooms.get(room_id) if room_id in self.rooms else room

    def dismiss_room(self, room_id: str, user_id: int):
        if room_id not in self.rooms: raise KeyError("房间不存在")
        room = self.rooms[room_id]
        if room.host != user_id: raise RuntimeError("不是房主")
        for p in room.players: self.user_to_room.pop(p.user_id, None)
        for s in room.spectators: self.user_to_room.pop(s.user_id, None)
        self.destroy_room(room_id)

    def kick_player(self, room_id: str, host_id: int, target_user_id: int):
        if room_id not in self.rooms: raise KeyError("房间不存在")
        room = self.rooms[room_id]
        if room.host != host_id: raise RuntimeError("不是房主")
        if host_id == target_user_id: self.leave_room(host_id); return
        if not any(p.user_id == target_user_id for p in room.players): raise ValueError("目标玩家不在房间中")
        room.players = [p for p in room.players if p.user_id != target_user_id]
        self.user_to_room.pop(target_user_id, None)

    def get_room_list(self) -> list[dict]:
        result = []
        for room in self.rooms.values():
            mpn = room.map_data.get("player_num", 4) if room.map_data else 4
            result.append({"id": room.id, "name": room.name, "currentPlayers": len(room.players),
                "maxPlayers": mpn, "status": room.status.value,
                "hasPassword": room.password_hash is not None, "allowSpectate": room.allow_spectate,
                "mapTitle": room.map_data.get("title", f"Map {room.map_id}") if room.map_data else f"Map {room.map_id}"})
        return result

    def get_room(self, room_id: str) -> Optional[Room]: return self.rooms.get(room_id)
    def get_room_by_user(self, user_id: int) -> Optional[Room]:
        rid = self.user_to_room.get(user_id)
        return self.rooms.get(rid) if rid else None

    def set_player_state(self, user_id: int, ready: bool):
        if user_id not in self.user_to_room: raise KeyError("不在房间中")
        room = self.rooms[self.user_to_room[user_id]]
        for p in room.players:
            if p.user_id == user_id: p.state = PlayerState.READY if ready else PlayerState.UNREADY; return
        raise ValueError("玩家不在房间玩家列表中")

    def select_force(self, user_id: int, seat: int) -> bool:
        if user_id not in self.user_to_room: raise KeyError("不在房间中")
        room = self.rooms[self.user_to_room[user_id]]; player = None
        for p in room.players:
            if p.user_id == user_id: player = p; break
        if player is None: raise KeyError("玩家不在房间中")
        if player.state == PlayerState.READY: raise RuntimeError("已准备，不可更换势力")
        max_seats = room.map_data.get("player_num", 4) if room.map_data else 4
        if seat < 1 or seat > max_seats: raise ValueError("无效的势力座次")
        for p in room.players:
            if p.seat == seat and p.user_id != user_id: raise RuntimeError("势力已被选择")
        player.seat = seat; return True

    def change_settings(self, room_id: str, host_id: int, **kwargs):
        if room_id not in self.rooms: raise KeyError("房间不存在")
        room = self.rooms[room_id]
        if room.host != host_id: raise RuntimeError("不是房主")
        if room.status == RoomStatus.PLAYING: raise RuntimeError("游戏进行中，不可修改设置")
        for k in ("fog_mode","random_spawn","allow_spectate","name","map_id"):
            if k in kwargs: setattr(room, k, kwargs[k])
        if "time_settings" in kwargs:
            ts = kwargs["time_settings"]; rts = room.time_settings
            rts.step_time = ts.get("step_time", rts.step_time); rts.game_time = ts.get("game_time", rts.game_time)
            rts.additional_time = ts.get("additional_time", rts.additional_time)

    def can_start_game(self, room_id: str) -> tuple[bool, str]:
        if room_id not in self.rooms: return False, "房间不存在"
        room = self.rooms[room_id]
        if len(room.players) < 2: return False, "玩家数不足"
        for p in room.players:
            if p.user_id != room.host and p.state != PlayerState.READY: return False, "有玩家未准备"
            if p.seat is None: return False, "有玩家未选择势力"
        return True, "可以开始"

    def start_game(self, room_id: str, host_id: int) -> Room:
        if room_id not in self.rooms: raise KeyError("房间不存在")
        room = self.rooms[room_id]
        if room.host != host_id: raise RuntimeError("不是房主")
        ok, msg = self.can_start_game(room_id)
        if not ok: raise RuntimeError(msg)
        room.status = RoomStatus.PLAYING; room.game_instance = {"started": True, "room_id": room_id}; return room

    def send_chat(self, room_id: str, user_id: int, message: str) -> dict:
        if room_id not in self.rooms: raise KeyError("房间不存在")
        room = self.rooms[room_id]
        if not any(p.user_id == user_id for p in room.players) and not any(s.user_id == user_id for s in room.spectators):
            raise ValueError("不在房间中")
        return {"user_id": user_id, "message": message, "timestamp": time.time()}

    def destroy_room(self, room_id: str):
        if room_id in self.rooms:
            for p in self.rooms[room_id].players: self.user_to_room.pop(p.user_id, None)
            for s in self.rooms[room_id].spectators: self.user_to_room.pop(s.user_id, None)
            del self.rooms[room_id]

    def transfer_host(self, room_id: str):
        room = self.rooms[room_id]
        if not room.players: return
        oldest = min([p for p in room.players if p.user_id != room.host], key=lambda p: (p.joined_at, p.user_id))
        for p in room.players: p.is_host = (p.user_id == oldest.user_id)
        room.host = oldest.user_id
