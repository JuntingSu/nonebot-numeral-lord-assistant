import pytest
from app.ws.room_manager import RoomManager, RoomStatus


# =========== 2.1 创建房间 ===========

@pytest.mark.asyncio
async def test_create_room_success():
    """创建房间：返回唯一 room_id，房主自动加入，状态 waiting."""
    mgr = RoomManager()
    room = mgr.create_room(name="Test Room", host_id=1)
    assert room.id is not None
    assert len(room.id) > 0
    assert room.status == RoomStatus.WAITING
    assert room.host == 1
    assert len(room.players) == 1
    assert room.players[0].user_id == 1
    assert room.players[0].is_host is True


@pytest.mark.asyncio
async def test_create_room_with_password():
    """创建带密码的房间，password_hash 应非空."""
    mgr = RoomManager()
    room = mgr.create_room(name="Secure Room", host_id=1, password="secret123")
    assert room.password_hash is not None
    assert room.password_hash != "secret123"  # 应为哈希，非明文


@pytest.mark.asyncio
async def test_create_room_with_custom_settings():
    """自定义 fogMode/randomSpawn/timeSettings 与传入一致."""
    mgr = RoomManager()
    room = mgr.create_room(
        name="Custom", host_id=1,
        fog_mode=True, random_spawn=True,
        time_settings={"step_time": 60, "game_time": 1200, "additional_time": 10},
    )
    assert room.fog_mode is True
    assert room.random_spawn is True
    assert room.time_settings.step_time == 60
    assert room.time_settings.game_time == 1200
    assert room.time_settings.additional_time == 10


@pytest.mark.asyncio
async def test_create_room_generates_unique_ids():
    """两次创建的房间 ID 应不同."""
    mgr = RoomManager()
    r1 = mgr.create_room(name="Room A", host_id=1)
    r2 = mgr.create_room(name="Room B", host_id=2)
    assert r1.id != r2.id


@pytest.mark.asyncio
async def test_create_room_room_in_manager():
    """创建后房间应存在于 RoomManager.rooms 中."""
    mgr = RoomManager()
    room = mgr.create_room(name="Tracked", host_id=1)
    assert room.id in mgr.rooms
    assert mgr.rooms[room.id] is room


@pytest.mark.asyncio
async def test_create_room_host_mapped_to_room():
    """房主 user_id 应映射到房间."""
    mgr = RoomManager()
    room = mgr.create_room(name="Mapped", host_id=42)
    assert mgr.user_to_room[42] == room.id


# =========== 2.2 加入房间 ===========

@pytest.mark.asyncio
async def test_join_room_success():
    """加入无密码房间."""
    mgr = RoomManager()
    mgr.create_room(name="Joinable", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    room = mgr.join_room(room_id, user_id=2, username="player2")
    assert len(room.players) == 2
    assert room.players[1].user_id == 2
    assert room.players[1].username == "player2"


@pytest.mark.asyncio
async def test_join_room_with_correct_password():
    """用正确密码加入."""
    mgr = RoomManager()
    mgr.create_room(name="Locked", host_id=1, password="abc123")
    room_id = list(mgr.rooms.keys())[0]
    room = mgr.join_room(room_id, user_id=2, username="p2", password="abc123")
    assert room is not None
    assert len(room.players) == 2


@pytest.mark.asyncio
async def test_join_room_wrong_password():
    """密码错误应抛出/返回错误."""
    mgr = RoomManager()
    mgr.create_room(name="Locked", host_id=1, password="abc123")
    room_id = list(mgr.rooms.keys())[0]
    with pytest.raises((ValueError, RuntimeError)):
        mgr.join_room(room_id, user_id=2, username="p2", password="wrong")


@pytest.mark.asyncio
async def test_join_room_full():
    """房间已满应拒绝."""
    mgr = RoomManager()
    # 2p map → max 2 players
    mgr.create_room(name="Full Test", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.join_room(room_id, user_id=3, username="p3")
    mgr.join_room(room_id, user_id=4, username="p4")
    with pytest.raises((ValueError, RuntimeError)):
        mgr.join_room(room_id, user_id=5, username="p5")


@pytest.mark.asyncio
async def test_join_room_not_found():
    """加入不存在的房间应报错."""
    mgr = RoomManager()
    with pytest.raises((KeyError, ValueError)):
        mgr.join_room("nonexistent", user_id=1, username="p1")


@pytest.mark.asyncio
async def test_join_room_as_spectator():
    """以观战者身份加入则进入 spectators 列表."""
    mgr = RoomManager()
    mgr.create_room(name="Spectate", host_id=1, allow_spectate=True)
    room_id = list(mgr.rooms.keys())[0]
    room = mgr.join_room(room_id, user_id=3, username="spec1", as_spectator=True)
    assert len(room.spectators) == 1
    assert room.spectators[0].user_id == 3
    assert room.spectators[0].state.name == "SPECTATING"


@pytest.mark.asyncio
async def test_join_room_during_game():
    """游戏进行中只允许观战者加入."""
    mgr = RoomManager()
    mgr.create_room(name="InGame", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.rooms[room_id].status = RoomStatus.PLAYING
    # 玩家加入应拒绝
    with pytest.raises((ValueError, RuntimeError)):
        mgr.join_room(room_id, user_id=2, username="p2")
    # 观战者加入应允许
    room = mgr.join_room(room_id, user_id=3, username="spec1", as_spectator=True)
    assert len(room.spectators) == 1


# =========== 2.3 退出房间 ===========

@pytest.mark.asyncio
async def test_leave_room_success():
    """非房主退出后从房间移除."""
    mgr = RoomManager()
    mgr.create_room(name="Leave Test", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    room = mgr.leave_room(user_id=2)
    assert len(room.players) == 1
    assert room.players[0].user_id == 1
    assert mgr.user_to_room.get(2) is None


@pytest.mark.asyncio
async def test_leave_room_host_transfer():
    """房主退出，有其他人时转移房主."""
    mgr = RoomManager()
    mgr.create_room(name="Transfer", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.join_room(room_id, user_id=3, username="p3")
    room = mgr.leave_room(user_id=1)
    assert room.host != 1
    assert room.host in (2, 3)
    # 新房主 is_host=True
    for p in room.players:
        if p.user_id == room.host:
            assert p.is_host is True


@pytest.mark.asyncio
async def test_leave_room_last_player_destroy():
    """最后一名玩家退出后房间销毁."""
    mgr = RoomManager()
    mgr.create_room(name="Destroy", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.leave_room(user_id=1)
    assert room_id not in mgr.rooms


@pytest.mark.asyncio
async def test_leave_room_not_in_room():
    """不在房间中调用退出应报错."""
    mgr = RoomManager()
    with pytest.raises((KeyError, ValueError)):
        mgr.leave_room(user_id=999)


# =========== 2.4 解散房间 ===========

@pytest.mark.asyncio
async def test_dismiss_room_as_host():
    """房主解散房间."""
    mgr = RoomManager()
    mgr.create_room(name="Dismiss", host_id=1)
    mgr.join_room(list(mgr.rooms.keys())[0], user_id=2, username="p2")
    room_id = list(mgr.rooms.keys())[0]
    mgr.dismiss_room(room_id, user_id=1)
    assert room_id not in mgr.rooms


@pytest.mark.asyncio
async def test_dismiss_room_as_non_host():
    """非房主解散房间应报错."""
    mgr = RoomManager()
    mgr.create_room(name="No Dismiss", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    with pytest.raises((ValueError, RuntimeError)):
        mgr.dismiss_room(room_id, user_id=2)
    assert room_id in mgr.rooms  # 房间仍在


@pytest.mark.asyncio
async def test_dismiss_room_clears_user_mappings():
    """解散房间应清除所有玩家的 user_to_room 映射."""
    mgr = RoomManager()
    mgr.create_room(name="Cleanup", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.dismiss_room(room_id, user_id=1)
    assert mgr.user_to_room.get(1) is None
    assert mgr.user_to_room.get(2) is None


# =========== 2.5 踢出玩家 ===========

@pytest.mark.asyncio
async def test_kick_player_as_host():
    """房主可踢出玩家."""
    mgr = RoomManager()
    mgr.create_room(name="Kick Test", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.kick_player(room_id, host_id=1, target_user_id=2)
    room = mgr.rooms[room_id]
    assert all(p.user_id != 2 for p in room.players)
    assert mgr.user_to_room.get(2) is None


@pytest.mark.asyncio
async def test_kick_player_as_non_host():
    """非房主踢人应报错."""
    mgr = RoomManager()
    mgr.create_room(name="No Kick", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.join_room(room_id, user_id=3, username="p3")
    with pytest.raises((ValueError, RuntimeError)):
        mgr.kick_player(room_id, host_id=2, target_user_id=3)


@pytest.mark.asyncio
async def test_kick_player_not_in_room():
    """踢出不在房间中的玩家应报错."""
    mgr = RoomManager()
    mgr.create_room(name="No Such Player", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    with pytest.raises((ValueError, RuntimeError)):
        mgr.kick_player(room_id, host_id=1, target_user_id=999)


@pytest.mark.asyncio
async def test_kick_self_host_leaves_room():
    """房主踢自己等同于退出."""
    mgr = RoomManager()
    mgr.create_room(name="Self Kick", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.kick_player(room_id, host_id=1, target_user_id=1)
    # 房主已退出，房主转移给 p2
    assert mgr.rooms[room_id].host == 2
    assert mgr.user_to_room.get(1) is None


# =========== 2.6 房间列表 ===========

@pytest.mark.asyncio
async def test_get_room_list_empty():
    """无房间时返回空列表."""
    mgr = RoomManager()
    rooms = mgr.get_room_list()
    assert isinstance(rooms, list)
    assert len(rooms) == 0


@pytest.mark.asyncio
async def test_get_room_list_with_rooms():
    """返回所有房间，无论状态如何（已修正：返回全部房间）. """
    mgr = RoomManager()
    r1 = mgr.create_room(name="Waiting Room", host_id=1)
    mgr.create_room(name="Playing Room", host_id=2)
    # 将第二个房间设为 playing
    rooms = list(mgr.rooms.values())
    for r in rooms:
        if r.name == "Playing Room":
            r.status = RoomStatus.PLAYING
    result = mgr.get_room_list()
    assert len(result) == 2
    names = [r["name"] for r in result]
    assert "Waiting Room" in names
    assert "Playing Room" in names
    # 每条记录含必要字段
    for entry in result:
        assert "id" in entry
        assert "name" in entry
        assert "currentPlayers" in entry
        assert "maxPlayers" in entry
        assert "status" in entry
        assert "hasPassword" in entry
        assert "allowSpectate" in entry
        assert "mapTitle" in entry


@pytest.mark.asyncio
async def test_get_room_list_room_info_correct():
    """房间列表的各字段内容正确."""
    mgr = RoomManager()
    mgr.create_room(
        name="Info Room", host_id=1,
        password="pass", allow_spectate=True,
    )
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    result = mgr.get_room_list()
    entry = result[0]
    assert entry["name"] == "Info Room"
    assert entry["currentPlayers"] == 2
    assert entry["hasPassword"] is True
    assert entry["allowSpectate"] is True
    assert entry["status"] == "waiting"
    assert "mapTitle" in entry
    assert entry["id"] == room_id
    assert entry["maxPlayers"] > 0
    assert isinstance(entry["mapTitle"], str)


@pytest.mark.asyncio
async def test_get_room_list_hides_empty_details():
    """没有密码的房间 hasPassword 应为 False."""
    mgr = RoomManager()
    mgr.create_room(name="No Pass", host_id=1)
    result = mgr.get_room_list()
    assert result[0]["hasPassword"] is False
