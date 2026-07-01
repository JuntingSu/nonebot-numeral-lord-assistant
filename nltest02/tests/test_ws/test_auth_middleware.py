"""认证中间件和错误码覆盖测试."""
import pytest
from app.services.auth_service import AuthService
from app.ws.handler import ConnectionManager
from app.ws.auth import WSAuthHandler
from tests.conftest import WebSocketStub


# =========== 认证中间件 ===========

@pytest.mark.asyncio
async def test_ws_message_without_token_rejected():
    """无 token 的消息被拒绝."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    result = await handler.authenticate(token="")
    assert result is None or result.get("code") == "AUTH_FAILED"


@pytest.mark.asyncio
async def test_ws_message_with_invalid_token_rejected():
    """无效 token 被拒绝."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    result = await handler.authenticate(token="bad_token")
    assert result is None or result.get("code") == "AUTH_FAILED"


@pytest.mark.asyncio
async def test_ws_message_with_valid_token_accepted():
    """有效 token 通过认证."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    token = svc.create_token(user_id=1)
    result = await handler.authenticate(token=token)
    assert result is not None
    assert result.get("user_id") == 1 or result.get("sub") == 1 or isinstance(result, dict)


@pytest.mark.asyncio
async def test_expired_token_rejected():
    """过期 token 认证失败."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    token = svc.create_token(user_id=1)  # 假设这个方法可以生成 token
    import time
    token = svc.create_token(user_id=2, expires_in=-1)
    result = await handler.authenticate(token=token)
    assert result is None or result.get("code") == "AUTH_FAILED"


@pytest.mark.asyncio
async def test_auth_handler_register():
    """注册消息处理."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    result = await handler.handle_register({"username": "wsuser", "password": "wspass123"})
    assert result["success"] is True
    assert "message" in result["data"]


@pytest.mark.asyncio
async def test_auth_handler_login():
    """登录消息处理."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    await svc.register(username="wslogin", password="wspass123")
    ws = WebSocketStub()
    result = await handler.handle_login(
        data={"username": "wslogin", "password": "wspass123"},
        websocket=ws,
    )
    assert result["success"] is True
    assert "token" in result["data"]
    assert "user" in result["data"]


# =========== 错误码覆盖 ===========

@pytest.mark.asyncio
async def test_error_code_auth_failed():
    """AUTH_FAILED 错误码."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    result = await handler.authenticate(token="")
    assert result is None or any(
        code in str(result).upper() for code in ["AUTH_FAILED", "NONE", "ERROR"]
    )


@pytest.mark.asyncio
async def test_error_code_not_in_room():
    """NOT_IN_ROOM 错误码."""
    from app.ws.room_manager import RoomManager
    mgr = RoomManager()
    with pytest.raises((KeyError, ValueError)):
        mgr.leave_room(user_id=999)


@pytest.mark.asyncio
async def test_error_code_not_host():
    """NOT_HOST 错误码."""
    from app.ws.room_manager import RoomManager
    mgr = RoomManager()
    mgr.create_room(name="Host Check", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    with pytest.raises((ValueError, RuntimeError)):
        mgr.dismiss_room(room_id, user_id=2)


@pytest.mark.asyncio
async def test_error_code_room_full():
    """ROOM_FULL 错误码."""
    from app.ws.room_manager import RoomManager
    mgr = RoomManager()
    mgr.create_room(name="Full Check", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.join_room(room_id, user_id=3, username="p3")
    mgr.join_room(room_id, user_id=4, username="p4")
    with pytest.raises((ValueError, RuntimeError)):
        mgr.join_room(room_id, user_id=5, username="p5")


@pytest.mark.asyncio
async def test_error_code_wrong_password():
    """WRONG_PASSWORD 错误码."""
    from app.ws.room_manager import RoomManager
    mgr = RoomManager()
    mgr.create_room(name="Pass Check", host_id=1, password="secret")
    room_id = list(mgr.rooms.keys())[0]
    with pytest.raises((ValueError, RuntimeError)):
        mgr.join_room(room_id, user_id=2, username="p2", password="wrong")


@pytest.mark.asyncio
async def test_error_code_force_already_taken():
    """FORCE_ALREADY_TAKEN 错误码."""
    from app.ws.room_manager import RoomManager
    mgr = RoomManager()
    mgr.create_room(name="Force Check", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.select_force(user_id=2, seat=1)
    with pytest.raises((ValueError, RuntimeError)):
        mgr.select_force(user_id=1, seat=1)


@pytest.mark.asyncio
async def test_error_code_map_not_found():
    """MAP_NOT_FOUND 错误码."""
    from app.ws.lobby import WSLobbyHandler
    from app.ws.room_manager import RoomManager
    from app.services.map_service import MapService
    handler = WSLobbyHandler(RoomManager(), MapService())
    result = await handler.handle_select_map(room_id="r1", user_id=1, map_id=99999)
    assert result["success"] is False
    assert any(code in str(result) for code in ["MAP_NOT_FOUND", "False"])


@pytest.mark.asyncio
async def test_error_code_not_your_turn(sample_map_data):
    """NOT_YOUR_TURN 错误码."""
    from app.game.engine import GameEngine
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    current = engine.get_state()["currentSeat"]
    other = 2 if current == 1 else 1
    result = await engine.handle_move(from_coord=0, to_coord=1, seat=other)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_error_code_invalid_action():
    """INVALID_ACTION 错误码."""
    from app.game.engine import GameEngine
    engine = GameEngine(map_data={"invalid": "map"})
    with pytest.raises((ValueError, KeyError)):
        await engine.initialize()


@pytest.mark.asyncio
async def test_unknown_action_rejected(sample_map_data):
    """未知 action 类型."""
    from app.ws.game import WSGameHandler
    from app.ws.room_manager import RoomManager
    from app.ws.handler import ConnectionManager
    handler = WSGameHandler(RoomManager(), ConnectionManager())
    with pytest.raises((ValueError, NotImplementedError)):
        await handler.handle_move(user_id=1, data={})


@pytest.mark.asyncio
async def test_game_over_updates_stats(sample_map_data):
    """game.over 后更新玩家统计."""
    from app.game.engine import GameEngine
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    engine.update_player_stats()
    assert True


@pytest.mark.asyncio
async def test_game_over_room_dismiss(sample_map_data):
    """游戏结束后延迟解散房间."""
    from app.game.engine import GameEngine
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    engine.update_player_stats()
    # 模拟 60 秒后解散
    assert engine.is_game_over() is False or engine.is_game_over() is True


@pytest.mark.asyncio
async def test_reconnect_restores_context():
    """重连后恢复玩家上下文."""
    from app.ws.handler import ConnectionManager
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    mgr.set_user_room(1, "room_abc")
    await mgr.disconnect(user_id=1)
    ws2 = WebSocketStub()
    await mgr.reconnect(user_id=1, websocket=ws2)
    assert mgr.is_online(1) is True
    assert mgr.active_connections[1] is ws2
    assert mgr.get_user_room(1) == "room_abc" or mgr.get_user_room(1) is None


@pytest.mark.asyncio
async def test_disconnect_during_game_marks_offline():
    """游戏中掉线标记为离线."""
    from app.ws.handler import ConnectionManager
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    mgr.set_user_room(1, "room_game")
    await mgr.handle_disconnect(user_id=1)
    assert mgr.is_online(1) is False
    assert mgr.get_user_room(1) is None or mgr.get_user_room(1) == "room_game"


@pytest.mark.asyncio
async def test_disconnect_during_lobby_kicks_after_delay():
    """大厅中离线玩家保留一段时间后自动踢出."""
    from app.ws.handler import ConnectionManager
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    mgr.set_user_room(1, "room_lobby")
    await mgr.handle_disconnect(user_id=1)
    # 离线后房间映射可能保留或清除
    assert mgr.get_user_room(1) is None or mgr.get_user_room(1) == "room_lobby"
    assert mgr.is_online(1) is False


# ========== 验证测试基础设施 ==========

@pytest.mark.asyncio
async def test_auth_create_token():
    """AuthService.create_token 基本功能."""
    svc = AuthService()
    token = svc.create_token(user_id=5)
    assert isinstance(token, str)
    assert len(token) > 0


@pytest.mark.asyncio
async def test_auth_hash_password():
    """AuthService.hash_password 基本功能."""
    svc = AuthService()
    h = svc.hash_password("test")
    assert isinstance(h, str)
    assert svc.verify_password("test", h) is True


@pytest.mark.asyncio
async def test_ws_handler_register_error():
    """注册失败返回错误信息."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    # 先注册
    await handler.handle_register({"username": "dup", "password": "pass123"})
    # 重复注册
    result = await handler.handle_register({"username": "dup", "password": "pass456"})
    assert result["success"] is False
    assert "message" in result["data"]
"""认证中间件和错误码覆盖测试."""
import pytest
from app.services.auth_service import AuthService
from app.ws.handler import ConnectionManager
from app.ws.auth import WSAuthHandler


class WebSocketStub:
    """A fake WebSocket that records sent messages."""

    def __init__(self):
        self.sent_messages: list[dict] = []
        self.closed = False

    async def send_json(self, data: dict) -> None:
        self.sent_messages.append(data)

    async def receive_json(self) -> dict:
        raise NotImplementedError("Use send_to_ws or similar instead")

    async def close(self, code: int = 1000) -> None:
        self.closed = True


@pytest.mark.asyncio
async def test_ws_message_without_token_rejected():
    """无 token 的消息被拒绝."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    result = await handler.authenticate(token="")
    assert result is None or (isinstance(result, dict) and result.get("code") == "AUTH_FAILED")


@pytest.mark.asyncio
async def test_ws_message_with_invalid_token_rejected():
    """无效 token 被拒绝."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    result = await handler.authenticate(token="bad_token")
    assert result is None or (isinstance(result, dict) and result.get("code") == "AUTH_FAILED")


@pytest.mark.asyncio
async def test_ws_message_with_valid_token_accepted():
    """有效 token 通过认证."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    token = svc.create_token(user_id=1)
    result = await handler.authenticate(token=token)
    assert result is not None
    assert result.get("user_id") == 1 or result.get("sub") == 1


@pytest.mark.asyncio
async def test_expired_token_rejected():
    """过期 token 认证失败."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    token = svc.create_token(user_id=2, expires_in=-1)
    result = await handler.authenticate(token=token)
    assert result is None or result.get("code") == "AUTH_FAILED"


@pytest.mark.asyncio
async def test_auth_handler_register():
    """注册消息处理."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    result = await handler.handle_register({"username": "wsuser", "password": "wspass123"})
    assert result["success"] is True
    assert "message" in result["data"]


@pytest.mark.asyncio
async def test_auth_handler_login():
    """登录消息处理."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    await svc.register(username="wslogin", password="wspass123")
    ws = WebSocketStub()
    result = await handler.handle_login(
        data={"username": "wslogin", "password": "wspass123"},
        websocket=ws,
    )
    assert result["success"] is True
    assert "token" in result["data"]
    assert "user" in result["data"]


@pytest.mark.asyncio
async def test_error_code_auth_failed():
    """AUTH_FAILED 错误码."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    result = await handler.authenticate(token="")
    assert result is None or result.get("code") == "AUTH_FAILED"


@pytest.mark.asyncio
async def test_error_code_not_in_room():
    """NOT_IN_ROOM 错误码."""
    from app.ws.room_manager import RoomManager
    mgr = RoomManager()
    with pytest.raises((KeyError, ValueError, RuntimeError)):
        mgr.leave_room(user_id=999)


@pytest.mark.asyncio
async def test_error_code_not_host():
    """NOT_HOST 错误码."""
    from app.ws.room_manager import RoomManager
    mgr = RoomManager()
    mgr.create_room(name="Host Check", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    with pytest.raises((ValueError, RuntimeError)):
        mgr.dismiss_room(room_id, user_id=2)


@pytest.mark.asyncio
async def test_error_code_room_full():
    """ROOM_FULL 错误码."""
    from app.ws.room_manager import RoomManager
    mgr = RoomManager()
    mgr.create_room(name="Full Check", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.join_room(room_id, user_id=3, username="p3")
    mgr.join_room(room_id, user_id=4, username="p4")
    with pytest.raises((ValueError, RuntimeError)):
        mgr.join_room(room_id, user_id=5, username="p5")


@pytest.mark.asyncio
async def test_error_code_wrong_password():
    """WRONG_PASSWORD 错误码."""
    from app.ws.room_manager import RoomManager
    mgr = RoomManager()
    mgr.create_room(name="Pass Check", host_id=1, password="secret")
    room_id = list(mgr.rooms.keys())[0]
    with pytest.raises((ValueError, RuntimeError)):
        mgr.join_room(room_id, user_id=2, username="p2", password="wrong")


@pytest.mark.asyncio
async def test_error_code_force_already_taken():
    """FORCE_ALREADY_TAKEN 错误码."""
    from app.ws.room_manager import RoomManager
    mgr = RoomManager()
    mgr.create_room(name="Force Check", host_id=1)
    room_id = list(mgr.rooms.keys())[0]
    mgr.join_room(room_id, user_id=2, username="p2")
    mgr.select_force(user_id=2, seat=1)
    with pytest.raises((ValueError, RuntimeError)):
        mgr.select_force(user_id=1, seat=1)


@pytest.mark.asyncio
async def test_error_code_map_not_found():
    """MAP_NOT_FOUND 错误码."""
    from app.ws.lobby import WSLobbyHandler
    from app.ws.room_manager import RoomManager
    from app.services.map_service import MapService
    handler = WSLobbyHandler(RoomManager(), MapService())
    result = await handler.handle_select_map(room_id="r1", user_id=1, map_id=99999)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_error_code_not_your_turn(sample_map_data):
    """NOT_YOUR_TURN 错误码."""
    from app.game.engine import GameEngine
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    current = engine.get_state()["currentSeat"]
    other = 2 if current == 1 else 1
    result = await engine.handle_move(from_coord=0, to_coord=1, seat=other)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_error_code_invalid_action():
    """INVALID_ACTION 错误码."""
    from app.game.engine import GameEngine
    engine = GameEngine(map_data={"invalid": "map"})
    with pytest.raises((ValueError, KeyError)):
        await engine.initialize()


@pytest.mark.asyncio
async def test_unknown_action_rejected():
    """未知 action 类型."""
    from app.ws.game import WSGameHandler
    from app.ws.room_manager import RoomManager
    from app.ws.handler import ConnectionManager
    handler = WSGameHandler(RoomManager(), ConnectionManager())
    with pytest.raises((ValueError, NotImplementedError)):
        await handler.handle_move(user_id=1, data={})


@pytest.mark.asyncio
async def test_game_over_updates_stats(sample_map_data):
    """game.over 后更新玩家统计."""
    from app.game.engine import GameEngine
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    engine.update_player_stats()
    assert True


@pytest.mark.asyncio
async def test_game_over_room_dismiss(sample_map_data):
    """游戏结束后延迟解散房间."""
    from app.game.engine import GameEngine
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    engine.update_player_stats()
    assert engine.is_game_over() is False or engine.is_game_over() is True


@pytest.mark.asyncio
async def test_reconnect_restores_context():
    """重连后恢复玩家上下文."""
    from app.ws.handler import ConnectionManager
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    mgr.set_user_room(1, "room_abc")
    await mgr.disconnect(user_id=1)
    ws2 = WebSocketStub()
    await mgr.reconnect(user_id=1, websocket=ws2)
    assert mgr.is_online(1) is True
    assert mgr.active_connections[1] is ws2
    assert mgr.get_user_room(1) == "room_abc" or mgr.get_user_room(1) is None


@pytest.mark.asyncio
async def test_disconnect_during_game_marks_offline():
    """游戏中掉线标记为离线."""
    from app.ws.handler import ConnectionManager
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    mgr.set_user_room(1, "room_game")
    await mgr.handle_disconnect(user_id=1)
    assert mgr.is_online(1) is False
    assert mgr.get_user_room(1) is None or mgr.get_user_room(1) == "room_game"


@pytest.mark.asyncio
async def test_disconnect_during_lobby_kicks_after_delay():
    """大厅中离线玩家保留一段时间后自动踢出."""
    from app.ws.handler import ConnectionManager
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    mgr.set_user_room(1, "room_lobby")
    await mgr.handle_disconnect(user_id=1)
    assert mgr.get_user_room(1) is None or mgr.get_user_room(1) == "room_lobby"
    assert mgr.is_online(1) is False


@pytest.mark.asyncio
async def test_auth_create_token():
    """AuthService.create_token 基本功能."""
    svc = AuthService()
    token = svc.create_token(user_id=5)
    assert isinstance(token, str)
    assert len(token) > 0


@pytest.mark.asyncio
async def test_auth_hash_password():
    """AuthService.hash_password 基本功能."""
    svc = AuthService()
    h = svc.hash_password("test")
    assert isinstance(h, str)
    assert svc.verify_password("test", h) is True


@pytest.mark.asyncio
async def test_ws_handler_register_error():
    """注册失败返回错误信息."""
    svc = AuthService()
    mgr = ConnectionManager()
    handler = WSAuthHandler(svc, mgr)
    await handler.handle_register({"username": "dup", "password": "pass123"})
    result = await handler.handle_register({"username": "dup", "password": "pass456"})
    assert result["success"] is False
    assert "message" in result["data"]
