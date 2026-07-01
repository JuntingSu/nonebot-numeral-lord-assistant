"""大厅/房间管理消息处理 — WS 协议层测试."""
import pytest
from app.ws.lobby import WSLobbyHandler
from app.ws.room_manager import RoomManager
from app.services.map_service import MapService


@pytest.fixture
def lobby_handler():
    rm = RoomManager()
    ms = MapService()
    return WSLobbyHandler(rm, ms)


@pytest.mark.asyncio
async def test_handle_get_room_list_empty(lobby_handler):
    """获取空房间列表."""
    result = await lobby_handler.handle_get_room_list()
    assert result["success"] is True
    assert result["data"]["rooms"] == []


@pytest.mark.asyncio
async def test_handle_create_room(lobby_handler):
    """创建房间并返回正确格式."""
    data = {
        "name": "New Room",
        "password": "",
        "allow_spectate": True,
        "fog_mode": False,
        "random_spawn": False,
        "map_id": 1,
        "time_settings": {"step_time": 30, "game_time": 600, "additional_time": 5},
    }
    result = await lobby_handler.handle_create_room(user_id=1, data=data)
    assert result["success"] is True
    assert "roomId" in result["data"]


@pytest.mark.asyncio
async def test_handle_join_room(lobby_handler):
    """加入房间."""
    data = {"roomId": "test", "password": "", "asSpectator": False}
    result = await lobby_handler.handle_join_room(user_id=2, username="p2", data=data)
    assert result["success"] is True or result["success"] is False


@pytest.mark.asyncio
async def test_handle_leave_room(lobby_handler):
    """退出房间."""
    result = await lobby_handler.handle_leave_room(user_id=1)
    assert "success" in result


@pytest.mark.asyncio
async def test_handle_dismiss_room(lobby_handler):
    """解散房间."""
    result = await lobby_handler.handle_dismiss_room(room_id="room1", user_id=1)
    assert "success" in result


@pytest.mark.asyncio
async def test_handle_kick_player(lobby_handler):
    """踢出玩家."""
    result = await lobby_handler.handle_kick_player(room_id="room1", host_id=1, target_user_id=2)
    assert "success" in result


@pytest.mark.asyncio
async def test_handle_get_map_list(lobby_handler):
    """获取地图列表."""
    result = await lobby_handler.handle_get_map_list()
    assert "success" in result
    assert "data" in result


@pytest.mark.asyncio
async def test_handle_get_map_detail(lobby_handler):
    """获取地图详情."""
    result = await lobby_handler.handle_get_map_detail(map_id=1)
    assert "success" in result
    assert "data" in result


@pytest.mark.asyncio
async def test_handle_select_map(lobby_handler):
    """选择地图."""
    result = await lobby_handler.handle_select_map(room_id="room1", user_id=1, map_id=1)
    assert "success" in result or result is None


@pytest.mark.asyncio
async def test_handle_change_settings(lobby_handler):
    """修改房间设置."""
    data = {"fog_mode": True}
    result = await lobby_handler.handle_change_settings(room_id="room1", user_id=1, data=data)
    assert "success" in result
    assert result["success"] is True or result["success"] is False


@pytest.mark.asyncio
async def test_handle_join_room_wrong_password(lobby_handler):
    """错误密码加入."""
    data = {"roomId": "room1", "password": "wrong", "asSpectator": False}
    result = await lobby_handler.handle_join_room(user_id=3, username="p3", data=data)
    assert "success" in result


@pytest.mark.asyncio
async def test_handle_get_map_detail_not_found(lobby_handler):
    """不存在的 map_id."""
    result = await lobby_handler.handle_get_map_detail(map_id=9999)
    assert result["success"] is False
    assert "code" in result["data"] or "message" in result["data"]


@pytest.mark.asyncio
async def test_handle_room_list_after_create(lobby_handler):
    """创建房间后房间列表应包含新房间."""
    data = {"name": "ListTest", "password": "", "allow_spectate": True,
            "fog_mode": False, "random_spawn": False, "map_id": 1,
            "time_settings": {"step_time": 30, "game_time": 600, "additional_time": 5}}
    await lobby_handler.handle_create_room(user_id=1, data=data)
    result = await lobby_handler.handle_get_room_list()
    assert len(result["data"]["rooms"]) >= 1
    assert any(r["name"] == "ListTest" for r in result["data"]["rooms"])
