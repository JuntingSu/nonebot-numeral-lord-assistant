import pytest
from app.ws.room_manager import (
    RoomManager, RoomStatus, PlayerState,
)


# =========== 3.1 准备状态 ===========

@pytest.mark.asyncio
async def test_ready_success():
    """玩家准备后 state 变为 ready."""
    mgr = RoomManager()
    mgr.create_room(name="Ready Test", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.set_player_state(user_id=2, ready=True)
    room = mgr.rooms[room_id]
    p2 = [p for p in room.players if p.user_id == 2][0]
    assert p2.state == PlayerState.READY


@pytest.mark.asyncio
async def test_unready_success():
    """玩家取消准备后 state 变回 unready."""
    mgr = RoomManager()
    mgr.create_room(name="Unready Test", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.set_player_state(user_id=2, ready=True)
    mgr.set_player_state(user_id=2, ready=False)
    room = mgr.rooms[room_id]
    p2 = [p for p in room.players if p.user_id == 2][0]
    assert p2.state == PlayerState.UNREADY


@pytest.mark.asyncio
async def test_ready_not_in_room():
    """不在房间的玩家准备应报错."""
    mgr = RoomManager()
    mgr.create_room(name="Isolated", host_id=1)
    mgr.set_player_state(user_id=1, ready=True)  # 房主自己准备
    with pytest.raises((KeyError, ValueError)):
        mgr.set_player_state(user_id=999, ready=True)


@pytest.mark.asyncio
async def test_ready_toggle_multiple_times():
    """切换准备/取消准备多次，状态始终正确."""
    mgr = RoomManager()
    mgr.create_room(name="Toggle", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    for _ in range(3):
        mgr.set_player_state(user_id=2, ready=True)
        mgr.set_player_state(user_id=2, ready=False)
    room = mgr.rooms[room_id]
    p2 = [p for p in room.players if p.user_id == 2][0]
    assert p2.state == PlayerState.UNREADY


# =========== 3.2 选择势力 ===========

@pytest.mark.asyncio
async def test_select_force_success():
    """选择未被占用的势力."""
    mgr = RoomManager()
    mgr.create_room(name="Force Test", host_id=1, map_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    ok = mgr.select_force(user_id=2, seat=2)
    assert ok is True
    room = mgr.rooms[room_id]
    p2 = [p for p in room.players if p.user_id == 2][0]
    assert p2.seat == 2


@pytest.mark.asyncio
async def test_select_force_already_taken():
    """选择已被占用的势力应返回 False/报错."""
    mgr = RoomManager()
    mgr.create_room(name="Taken", host_id=1, map_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.select_force(user_id=2, seat=1)
    with pytest.raises((ValueError, RuntimeError)):
        mgr.select_force(user_id=1, seat=1)


@pytest.mark.asyncio
async def test_select_force_after_ready():
    """已准备玩家不可更换势力."""
    mgr = RoomManager()
    mgr.create_room(name="Locked", host_id=1, map_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.set_player_state(user_id=2, ready=True)
    with pytest.raises((ValueError, RuntimeError)):
        mgr.select_force(user_id=2, seat=2)


@pytest.mark.asyncio
async def test_select_force_invalid_seat():
    """选择不存在地图的势力座次应报错."""
    mgr = RoomManager()
    mgr.create_room(name="Invalid Seat", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    with pytest.raises((ValueError, RuntimeError)):
        mgr.select_force(user_id=2, seat=99)


@pytest.mark.asyncio
async def test_select_force_not_in_room():
    """不在房间选择势力应报错."""
    mgr = RoomManager()
    mgr.create_room(name="Stranger", host_id=1)
    with pytest.raises((KeyError, ValueError)):
        mgr.select_force(user_id=999, seat=1)


# =========== 3.3 开始游戏 ===========

@pytest.mark.asyncio
async def test_start_game_all_ready():
    """所有非房主玩家已准备，房主可开始."""
    mgr = RoomManager()
    mgr.create_room(name="Start Game", host_id=1, map_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.select_force(user_id=1, seat=1)
    mgr.select_force(user_id=2, seat=2)
    mgr.set_player_state(user_id=2, ready=True)
    ok, msg = mgr.can_start_game(room_id)
    assert ok is True


@pytest.mark.asyncio
async def test_start_game_not_all_ready():
    """有玩家未准备则不可开始."""
    mgr = RoomManager()
    mgr.create_room(name="Not Ready", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.select_force(user_id=1, seat=1)
    mgr.select_force(user_id=2, seat=2)
    ok, msg = mgr.can_start_game(room_id)
    assert ok is False
    assert "ready" in msg.lower()


@pytest.mark.asyncio
async def test_start_game_not_enough_players():
    """玩家数不足 2 人不可开始."""
    mgr = RoomManager()
    mgr.create_room(name="Solo", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    ok, msg = mgr.can_start_game(room_id)
    assert ok is False
    assert "player" in msg.lower()


@pytest.mark.asyncio
async def test_start_game_force_not_selected():
    """有玩家未选择势力不可开始."""
    mgr = RoomManager()
    mgr.create_room(name="No Force", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.select_force(user_id=1, seat=1)
    mgr.set_player_state(user_id=2, ready=True)
    ok, msg = mgr.can_start_game(room_id)
    assert ok is False


# =========== 3.4 修改房间设置 ===========

@pytest.mark.asyncio
async def test_change_settings_as_host():
    """房主修改设置应生效."""
    mgr = RoomManager()
    mgr.create_room(name="Settings", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.change_settings(room_id, host_id=1, fog_mode=True, random_spawn=True)
    room = mgr.rooms[room_id]
    assert room.fog_mode is True
    assert room.random_spawn is True


@pytest.mark.asyncio
async def test_change_settings_as_non_host():
    """非房主修改设置应报错."""
    mgr = RoomManager()
    mgr.create_room(name="Blocked", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    with pytest.raises((ValueError, RuntimeError)):
        mgr.change_settings(room_id, host_id=2, fog_mode=True)


@pytest.mark.asyncio
async def test_change_settings_during_game():
    """游戏进行中修改设置应报错."""
    mgr = RoomManager()
    mgr.create_room(name="Playing", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.rooms[room_id].status = RoomStatus.PLAYING
    with pytest.raises((ValueError, RuntimeError)):
        mgr.change_settings(room_id, host_id=1, fog_mode=True)


@pytest.mark.asyncio
async def test_change_settings_partial_update():
    """仅修改部分设置，其他设置保持不变."""
    mgr = RoomManager()
    mgr.create_room(
        name="Partial", host_id=1,
        fog_mode=False, random_spawn=True,
    )
    room_id = list(mgr.rooms.keys())[0]
    mgr.change_settings(room_id, host_id=1, fog_mode=True)
    room = mgr.rooms[room_id]
    assert room.fog_mode is True
    assert room.random_spawn is True  # 保持不变


# =========== 3.5 聊天 ===========

@pytest.mark.asyncio
async def test_chat_message_in_room():
    """房间内聊天消息转发给其他人."""
    mgr = RoomManager()
    mgr.create_room(name="Chat Room", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    msg = mgr.send_chat(room_id, user_id=1, message="Hello everyone!")
    assert msg["user_id"] == 1
    assert msg["message"] == "Hello everyone!"
    assert "timestamp" in msg


@pytest.mark.asyncio
async def test_chat_empty_message():
    """空消息应被允许或自动过滤."""
    mgr = RoomManager()
    mgr.create_room(name="Empty Chat", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    msg = mgr.send_chat(room_id, user_id=1, message="")
    assert msg is not None


@pytest.mark.asyncio
async def test_chat_not_in_room():
    """不在房间发送聊天应报错."""
    mgr = RoomManager()
    mgr.create_room(name="No Chat", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    with pytest.raises((KeyError, ValueError)):
        mgr.send_chat(room_id, user_id=999, message="hi")


@pytest.mark.asyncio
async def test_chat_spectator_can_chat():
    """观战者也可以发送聊天消息."""
    mgr = RoomManager()
    mgr.create_room(name="Spec Chat", host_id=1, allow_spectate=True)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="spec1", as_spectator=True)
    msg = mgr.send_chat(room_id, user_id=2, message="I see you!")
    assert msg["message"] == "I see you!"
    assert msg["user_id"] == 2


# =========== 房间管理进阶场景 ===========

@pytest.mark.asyncio
async def test_join_room_already_in_room():
    """已在房间的玩家再次加入不应重复添加."""
    mgr = RoomManager()
    mgr.create_room(name="Double", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    with pytest.raises((ValueError, RuntimeError)):
        mgr.join_room(room_id, user_id=1, username="host")


@pytest.mark.asyncio
async def test_snapshot_on_start_game():
    """开始游戏后房间状态变为 playing."""
    mgr = RoomManager()
    mgr.create_room(name="Start Check", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.select_force(user_id=1, seat=1)
    mgr.select_force(user_id=2, seat=2)
    mgr.set_player_state(user_id=2, ready=True)
    mgr.start_game(room_id, host_id=1)
    assert mgr.rooms[room_id].status == RoomStatus.PLAYING
    assert mgr.rooms[room_id].game_instance is not None


@pytest.mark.asyncio
async def test_host_transfer_order():
    """房主转移按加入顺序."""
    mgr = RoomManager()
    mgr.create_room(name="Order", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.join_room(room_id, user_id=3, username="p3")
    mgr.leave_room(user_id=1)
    assert mgr.rooms[room_id].host == 2  # p2 先加入
    mgr.leave_room(user_id=2)
    assert mgr.rooms[room_id].host == 3
@pytest.mark.asyncio
async def test_start_game_not_all_ready():
    """有玩家未准备则不可开始."""
    mgr = RoomManager()
    mgr.create_room(name="Not Ready", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.select_force(user_id=1, seat=1)
    mgr.select_force(user_id=2, seat=2)
    ok, msg = mgr.can_start_game(room_id)
    assert ok is False
    assert any(kw in msg for kw in ["准备", "ready", "未准备"])
@pytest.mark.asyncio
async def test_start_game_not_enough_players():
    """玩家数不足 2 人不可开始."""
    mgr = RoomManager()
    mgr.create_room(name="Solo", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    ok, msg = mgr.can_start_game(room_id)
    assert ok is False
    assert any(kw in msg for kw in ["玩家", "player", "人数不足", "数不足"])
@pytest.mark.asyncio
async def test_start_game_force_not_selected():
    """有玩家未选择势力不可开始."""
    mgr = RoomManager()
    mgr.create_room(name="No Force", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.select_force(user_id=1, seat=1)
    mgr.set_player_state(user_id=2, ready=True)
    ok, msg = mgr.can_start_game(room_id)
    assert ok is False
@pytest.mark.asyncio
async def test_start_game_all_ready():
    """所有非房主玩家已准备，房主可开始."""
    mgr = RoomManager()
    mgr.create_room(name="Start Game", host_id=1, map_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.select_force(user_id=1, seat=1)
    mgr.select_force(user_id=2, seat=2)
    mgr.set_player_state(user_id=2, ready=True)
    ok, msg = mgr.can_start_game(room_id)
    assert ok is True
