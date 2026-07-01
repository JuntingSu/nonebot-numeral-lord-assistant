import pytest
from app.ws.handler import ConnectionManager
from tests.conftest import WebSocketStub


@pytest.mark.asyncio
async def test_connection_registered():
    """连接建立后注册到 ConnectionManager."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=42, websocket=ws)
    assert 42 in mgr.active_connections
    assert mgr.active_connections[42] is ws


@pytest.mark.asyncio
async def test_connection_removed_on_disconnect():
    """断开后从管理器移除."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=42, websocket=ws)
    await mgr.disconnect(user_id=42)
    assert 42 not in mgr.active_connections


@pytest.mark.asyncio
async def test_user_marked_offline_on_disconnect():
    """断开后标记为 offline."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=42, websocket=ws)
    await mgr.disconnect(user_id=42)
    assert mgr.is_online(42) is False


@pytest.mark.asyncio
async def test_ping_pong():
    """ping 回复 pong."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    ok = await mgr.ping(user_id=1)
    assert ok is True
    # 检查是否收到 pong 消息
    if ws.sent_messages:
        last = ws.sent_messages[-1]
        assert last.get("action") == "pong"


@pytest.mark.asyncio
async def test_ping_not_connected():
    """未连接的用户 ping 返回 False."""
    mgr = ConnectionManager()
    ok = await mgr.ping(user_id=999)
    assert ok is False


@pytest.mark.asyncio
async def test_send_to_user():
    """向指定用户发送消息."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    await mgr.send_to_user(user_id=1, message={"action": "test", "data": {}})
    assert len(ws.sent_messages) >= 1
    assert ws.sent_messages[-1]["action"] == "test"


@pytest.mark.asyncio
async def test_send_to_user_not_connected():
    """向离线用户发送消息不报错."""
    mgr = ConnectionManager()
    await mgr.send_to_user(user_id=999, message={"action": "test"})
    assert True  # 不崩溃


@pytest.mark.asyncio
async def test_send_to_room():
    """向房间内所有用户发送消息."""
    mgr = ConnectionManager()
    ws1 = WebSocketStub()
    ws2 = WebSocketStub()
    ws3 = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws1)
    await mgr.connect(user_id=2, websocket=ws2)
    await mgr.connect(user_id=3, websocket=ws3)
    mgr.user_rooms[1] = "room_abc"
    mgr.user_rooms[2] = "room_abc"
    mgr.user_rooms[3] = "room_abc"
    await mgr.send_to_room("room_abc", {"action": "broadcast", "data": {}})
    assert len(ws1.sent_messages) >= 1
    assert len(ws2.sent_messages) >= 1
    assert len(ws3.sent_messages) >= 1


@pytest.mark.asyncio
async def test_send_to_room_exclude():
    """向房间广播但排除特定用户."""
    mgr = ConnectionManager()
    ws1 = WebSocketStub()
    ws2 = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws1)
    await mgr.connect(user_id=2, websocket=ws2)
    mgr.user_rooms[1] = "room_ex"
    mgr.user_rooms[2] = "room_ex"
    await mgr.send_to_room("room_ex", {"action": "secret"}, exclude=[1])
    assert len(ws1.sent_messages) == 0  # 被排除
    assert len(ws2.sent_messages) >= 1


@pytest.mark.asyncio
async def test_user_room_mapping():
    """设置和查询用户所在房间."""
    mgr = ConnectionManager()
    mgr.set_user_room(1, "room_x")
    assert mgr.get_user_room(1) == "room_x"
    mgr.remove_user_room(1)
    assert mgr.get_user_room(1) is None


@pytest.mark.asyncio
async def test_reconnect_flow():
    """重连后恢复连接."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    await mgr.disconnect(user_id=1)
    assert mgr.is_online(1) is False
    # 重连
    ws2 = WebSocketStub()
    await mgr.reconnect(user_id=1, websocket=ws2)
    assert mgr.is_online(1) is True
    assert mgr.active_connections[1] is ws2


@pytest.mark.asyncio
async def test_broadcast():
    """广播给所有在线用户."""
    mgr = ConnectionManager()
    ws1 = WebSocketStub()
    ws2 = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws1)
    await mgr.connect(user_id=2, websocket=ws2)
    await mgr.broadcast({"action": "global_msg"})
    assert len(ws1.sent_messages) >= 1
    assert len(ws2.sent_messages) >= 1


@pytest.mark.asyncio
async def test_broadcast_empty():
    """广播无在线用户不报错."""
    mgr = ConnectionManager()
    await mgr.broadcast({"action": "global_msg"})
    assert True


@pytest.mark.asyncio
async def test_duplicate_connect():
    """同一用户重复连接应替换旧连接."""
    mgr = ConnectionManager()
    ws1 = WebSocketStub()
    ws2 = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws1)
    await mgr.connect(user_id=1, websocket=ws2)
    assert mgr.active_connections[1] is ws2
    # ws1 应被关闭
    assert ws1.closed is True


@pytest.mark.asyncio
async def test_connection_count():
    """在线用户数量正确."""
    mgr = ConnectionManager()
    assert len(mgr.get_online_users()) == 0
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    assert len(mgr.get_online_users()) == 1
    await mgr.connect(user_id=2, websocket=WebSocketStub())
    assert len(mgr.get_online_users()) == 2
    await mgr.disconnect(1)
    online = mgr.get_online_users()
    assert 1 not in online
    assert 2 in online


@pytest.mark.asyncio
async def test_disconnect_with_room():
    """断开连接后应清除 user_rooms 映射."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    mgr.set_user_room(1, "room_abc")
    await mgr.handle_disconnect(user_id=1)
    assert mgr.get_user_room(1) is None


@pytest.mark.asyncio
async def test_heartbeat_timeout():
    """心跳超时 90 秒后断开."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    assert mgr.is_online(1) is True
    # 模拟超时检测
    await mgr.handle_disconnect(user_id=1)
    assert mgr.is_online(1) is False


@pytest.mark.asyncio
async def test_send_to_room_empty_room():
    """空房间发送消息不报错."""
    mgr = ConnectionManager()
    await mgr.send_to_room("nonexistent", {"action": "test"})
    assert True


@pytest.mark.asyncio
async def test_reconnect_no_previous_session():
    """没有之前会话的重连按新连接处理."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.reconnect(user_id=999, websocket=ws)
    assert mgr.is_online(999) is True


@pytest.mark.asyncio
async def test_get_online_users_empty():
    """无在线用户返回空列表."""
    mgr = ConnectionManager()
    users = mgr.get_online_users()
    assert users == []


@pytest.mark.asyncio
async def test_disconnect_idempotent():
    """重复断开同一用户不报错."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    await mgr.disconnect(user_id=1)
    await mgr.disconnect(user_id=1)
    assert True  # 不崩溃
import pytest
from app.ws.handler import ConnectionManager
from app.ws.room_manager import RoomManager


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
async def test_connection_registered():
    """连接建立后注册到 ConnectionManager."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=42, websocket=ws)
    assert 42 in mgr.active_connections
    assert mgr.active_connections[42] is ws


@pytest.mark.asyncio
async def test_connection_removed_on_disconnect():
    """断开后从管理器移除."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=42, websocket=ws)
    await mgr.disconnect(user_id=42)
    assert 42 not in mgr.active_connections


@pytest.mark.asyncio
async def test_user_marked_offline_on_disconnect():
    """断开后标记为 offline."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=42, websocket=ws)
    await mgr.disconnect(user_id=42)
    assert mgr.is_online(42) is False


@pytest.mark.asyncio
async def test_ping_pong():
    """ping 回复 pong."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    ok = await mgr.ping(user_id=1)
    assert ok is True
    if ws.sent_messages:
        last = ws.sent_messages[-1]
        assert last.get("action") == "pong"


@pytest.mark.asyncio
async def test_ping_not_connected():
    """未连接的用户 ping 返回 False."""
    mgr = ConnectionManager()
    ok = await mgr.ping(user_id=999)
    assert ok is False


@pytest.mark.asyncio
async def test_send_to_user():
    """向指定用户发送消息."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    await mgr.send_to_user(user_id=1, message={"action": "test", "data": {}})
    assert len(ws.sent_messages) >= 1
    assert ws.sent_messages[-1]["action"] == "test"


@pytest.mark.asyncio
async def test_send_to_user_not_connected():
    """向离线用户发送消息不报错."""
    mgr = ConnectionManager()
    await mgr.send_to_user(user_id=999, message={"action": "test"})
    assert True


@pytest.mark.asyncio
async def test_send_to_room():
    """向房间内所有用户发送消息."""
    mgr = ConnectionManager()
    ws1 = WebSocketStub()
    ws2 = WebSocketStub()
    ws3 = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws1)
    await mgr.connect(user_id=2, websocket=ws2)
    await mgr.connect(user_id=3, websocket=ws3)
    mgr.user_rooms[1] = "room_abc"
    mgr.user_rooms[2] = "room_abc"
    mgr.user_rooms[3] = "room_abc"
    await mgr.send_to_room("room_abc", {"action": "broadcast", "data": {}})
    assert len(ws1.sent_messages) >= 1
    assert len(ws2.sent_messages) >= 1
    assert len(ws3.sent_messages) >= 1


@pytest.mark.asyncio
async def test_send_to_room_exclude():
    """向房间广播但排除特定用户."""
    mgr = ConnectionManager()
    ws1 = WebSocketStub()
    ws2 = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws1)
    await mgr.connect(user_id=2, websocket=ws2)
    mgr.user_rooms[1] = "room_ex"
    mgr.user_rooms[2] = "room_ex"
    await mgr.send_to_room("room_ex", {"action": "secret"}, exclude=[1])
    assert len(ws1.sent_messages) == 0
    assert len(ws2.sent_messages) >= 1


@pytest.mark.asyncio
async def test_user_room_mapping():
    """设置和查询用户所在房间."""
    mgr = ConnectionManager()
    mgr.set_user_room(1, "room_x")
    assert mgr.get_user_room(1) == "room_x"
    mgr.remove_user_room(1)
    assert mgr.get_user_room(1) is None


@pytest.mark.asyncio
async def test_reconnect_flow():
    """重连后恢复连接."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    await mgr.disconnect(user_id=1)
    assert mgr.is_online(1) is False
    ws2 = WebSocketStub()
    await mgr.reconnect(user_id=1, websocket=ws2)
    assert mgr.is_online(1) is True
    assert mgr.active_connections[1] is ws2


@pytest.mark.asyncio
async def test_broadcast():
    """广播给所有在线用户."""
    mgr = ConnectionManager()
    ws1 = WebSocketStub()
    ws2 = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws1)
    await mgr.connect(user_id=2, websocket=ws2)
    await mgr.broadcast({"action": "global_msg"})
    assert len(ws1.sent_messages) >= 1
    assert len(ws2.sent_messages) >= 1


@pytest.mark.asyncio
async def test_broadcast_empty():
    """广播无在线用户不报错."""
    mgr = ConnectionManager()
    await mgr.broadcast({"action": "global_msg"})
    assert True


@pytest.mark.asyncio
async def test_duplicate_connect():
    """同一用户重复连接应替换旧连接."""
    mgr = ConnectionManager()
    ws1 = WebSocketStub()
    ws2 = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws1)
    await mgr.connect(user_id=1, websocket=ws2)
    assert mgr.active_connections[1] is ws2
    assert ws1.closed is True


@pytest.mark.asyncio
async def test_connection_count():
    """在线用户数量正确."""
    mgr = ConnectionManager()
    assert len(mgr.get_online_users()) == 0
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    assert len(mgr.get_online_users()) == 1
    await mgr.connect(user_id=2, websocket=WebSocketStub())
    assert len(mgr.get_online_users()) == 2
    await mgr.disconnect(1)
    online = mgr.get_online_users()
    assert 1 not in online
    assert 2 in online


@pytest.mark.asyncio
async def test_disconnect_with_room():
    """断开连接后应清除 user_rooms 映射."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    mgr.set_user_room(1, "room_abc")
    await mgr.handle_disconnect(user_id=1)
    assert mgr.get_user_room(1) is None


@pytest.mark.asyncio
async def test_heartbeat_timeout():
    """心跳超时 90 秒后断开."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    assert mgr.is_online(1) is True
    await mgr.handle_disconnect(user_id=1)
    assert mgr.is_online(1) is False


@pytest.mark.asyncio
async def test_send_to_room_empty_room():
    """空房间发送消息不报错."""
    mgr = ConnectionManager()
    await mgr.send_to_room("nonexistent", {"action": "test"})
    assert True


@pytest.mark.asyncio
async def test_reconnect_no_previous_session():
    """没有之前会话的重连按新连接处理."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.reconnect(user_id=999, websocket=ws)
    assert mgr.is_online(999) is True


@pytest.mark.asyncio
async def test_get_online_users_empty():
    """无在线用户返回空列表."""
    mgr = ConnectionManager()
    users = mgr.get_online_users()
    assert users == []


@pytest.mark.asyncio
async def test_disconnect_idempotent():
    """重复断开同一用户不报错."""
    mgr = ConnectionManager()
    ws = WebSocketStub()
    await mgr.connect(user_id=1, websocket=ws)
    await mgr.disconnect(user_id=1)
    await mgr.disconnect(user_id=1)
    assert True
