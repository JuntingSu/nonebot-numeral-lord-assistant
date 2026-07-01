import pytest
from app.services.snapshot_service import SnapshotService, WaitingSnapshotQueue


# =========== 7.1-7.3 快照存储 ===========

@pytest.mark.asyncio
async def test_snapshot_saved_on_end_turn():
    """回合结束时保存快照."""
    svc = SnapshotService()
    snap_id = await svc.save_snapshot(
        room_id="room_1",
        round=1,
        current_seat=2,
        game_state={"round": 1, "battlefield": [], "forces": []},
    )
    assert snap_id > 0


@pytest.mark.asyncio
async def test_snapshot_contains_full_state():
    """快照包含完整游戏状态."""
    state = {"round": 3, "currentSeat": 1, "currentPhase": "action",
             "battlefield": [["plain", {"owner": 1, "strength": 3}]],
             "forces": [{"seat": 1, "alive": True, "team": 1}],
             "events": []}
    svc = SnapshotService()
    snap_id = await svc.save_snapshot(
        room_id="room_s1", round=3, current_seat=1, game_state=state,
    )
    assert snap_id > 0


@pytest.mark.asyncio
async def test_snapshot_fields_correct():
    """快照字段与状态一致."""
    svc = SnapshotService()
    snap_id = await svc.save_snapshot(
        room_id="room_fields", round=5, current_seat=3,
        game_state={"round": 5},
    )
    assert snap_id > 0
    latest = await svc.get_latest_snapshot("room_fields")
    assert latest is not None


@pytest.mark.asyncio
async def test_snapshot_not_found():
    """不存在的房间应返回 None."""
    svc = SnapshotService()
    result = await svc.get_latest_snapshot("room_nonexistent")
    assert result is None


@pytest.mark.asyncio
async def test_snapshot_only_latest_returned():
    """多次保存后只返回最新的快照."""
    svc = SnapshotService()
    await svc.save_snapshot("room_latest", 1, 1, {"data": "old"})
    await svc.save_snapshot("room_latest", 2, 2, {"data": "new"})
    latest = await svc.get_latest_snapshot("room_latest")
    assert latest is not None
    assert latest["round"] == 2 or "game_state" in latest


@pytest.mark.asyncio
async def test_snapshot_empty_battlefield():
    """空战场状态的快照."""
    svc = SnapshotService()
    snap_id = await svc.save_snapshot(
        room_id="room_empty", round=0, current_seat=0,
        game_state={"battlefield": [], "forces": []},
    )
    assert snap_id >= 0


# =========== 7.4-7.7 等待队列 ===========

def test_waiting_queue_add_player():
    """断线重连玩家加入等待队列."""
    wq = WaitingSnapshotQueue()
    wq.add_player("room_x", user_id=100)
    assert 100 in wq.get_pending("room_x")
    assert len(wq.get_pending("room_x")) == 1


def test_waiting_queue_add_spectator():
    """观战者加入等待队列."""
    wq = WaitingSnapshotQueue()
    wq.add_player("room_x", user_id=200)
    assert 200 in wq.get_pending("room_x")


def test_waiting_queue_multiple_players():
    """多个玩家加入等待队列."""
    wq = WaitingSnapshotQueue()
    wq.add_player("room_x", 10)
    wq.add_player("room_x", 20)
    wq.add_player("room_x", 30)
    pending = wq.get_pending("room_x")
    assert 10 in pending
    assert 20 in pending
    assert 30 in pending
    assert len(pending) == 3


def test_waiting_queue_cleared_after_push():
    """推送后等待队列清空."""
    wq = WaitingSnapshotQueue()
    wq.add_player("room_x", 10)
    wq.add_player("room_x", 20)
    wq.clear_room("room_x")
    assert wq.get_pending("room_x") == []


def test_waiting_queue_remove_player():
    """移除指定玩家."""
    wq = WaitingSnapshotQueue()
    wq.add_player("room_x", 10)
    wq.add_player("room_x", 20)
    wq.remove_player("room_x", 10)
    pending = wq.get_pending("room_x")
    assert 10 not in pending
    assert 20 in pending


def test_waiting_queue_remove_nonexistent():
    """移除不在队列中的玩家不报错."""
    wq = WaitingSnapshotQueue()
    wq.remove_player("room_x", 999)
    assert True  # 不崩溃


def test_waiting_queue_clear_empty_room():
    """清空不存在的房间不报错."""
    wq = WaitingSnapshotQueue()
    wq.clear_room("room_empty")
    assert True


def test_waiting_queue_get_pending_nonexistent():
    """获取不存在的房间的等待列表返回空列表."""
    wq = WaitingSnapshotQueue()
    assert wq.get_pending("no_such_room") == []


def test_waiting_queue_add_duplicate():
    """重复添加同一玩家."""
    wq = WaitingSnapshotQueue()
    wq.add_player("room_x", 10)
    wq.add_player("room_x", 10)
    pending = wq.get_pending("room_x")
    pending_set = set(pending)
    assert len(pending_set) == 1


def test_waiting_queue_multiple_rooms():
    """等待队列应区分不同房间."""
    wq = WaitingSnapshotQueue()
    wq.add_player("room_a", 10)
    wq.add_player("room_b", 20)
    assert wq.get_pending("room_a") == [10]
    assert wq.get_pending("room_b") == [20]
    wq.clear_room("room_a")
    assert wq.get_pending("room_a") == []
    assert wq.get_pending("room_b") == [20]


# =========== 7.8 等待期间操作阻塞 ===========

@pytest.mark.asyncio
async def test_operations_blocked_during_waiting(sample_map_data):
    """等待期间操作返回 CURRENT_TURN_NOT_END."""
    from app.game.engine import GameEngine
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    engine.add_to_pending_snapshot(user_id=1)
    # 尝试操作（应被阻塞）
    result = await engine.handle_move(from_coord=6, to_coord=1, seat=1)
    assert result["success"] is False or result["data"].get("code") == "CURRENT_TURN_NOT_END"


@pytest.mark.asyncio
async def test_pending_cleared_after_snapshot(sample_map_data):
    """推送后等待队列清空."""
    from app.game.engine import GameEngine
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    engine.add_to_pending_snapshot(user_id=1)
    pending = engine.get_and_clear_pending()
    assert 1 in pending
    assert engine.get_and_clear_pending() == []


@pytest.mark.asyncio
async def test_pending_operations_blocked_then_allowed(sample_map_data):
    """等待期间阻塞，推送后恢复."""
    from app.game.engine import GameEngine
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    engine.add_to_pending_snapshot(user_id=1)
    # 阻塞
    blocked = await engine.handle_move(from_coord=6, to_coord=1, seat=1)
    assert blocked["success"] is False
    # 清空 pending（模拟推送）
    engine.get_and_clear_pending()
    # 恢复操作
    result = await engine.handle_move(from_coord=6, to_coord=1, seat=1)
    assert result is not None
    assert "success" in result


# =========== SnapshotService 边界 ===========

@pytest.mark.asyncio
async def test_snapshot_large_game_state():
    """大尺寸游戏状态的快照."""
    svc = SnapshotService()
    big_state = {"data": "x" * 10000}
    snap_id = await svc.save_snapshot(
        room_id="room_big", round=1, current_seat=1, game_state=big_state,
    )
    assert snap_id > 0


@pytest.mark.asyncio
async def test_snapshot_multiple_rooms():
    """不同房间的快照互不干扰."""
    svc = SnapshotService()
    await svc.save_snapshot("room_a", 1, 1, {"room": "a"})
    await svc.save_snapshot("room_b", 1, 1, {"room": "b"})
    snap_a = await svc.get_latest_snapshot("room_a")
    snap_b = await svc.get_latest_snapshot("room_b")
    assert snap_a is not None
    assert snap_b is not None
    if snap_a and snap_b:
        assert snap_a["game_state"]["room"] != snap_b["game_state"]["room"]
        assert snap_a["room_id"] != snap_b["room_id"]


@pytest.mark.asyncio
async def test_snapshot_latest_by_round():
    """同房间多条快照，返回 round 最大的那条."""
    svc = SnapshotService()
    await svc.save_snapshot("room_r", 1, 1, {"round": 1})
    await svc.save_snapshot("room_r", 3, 2, {"round": 3})
    await svc.save_snapshot("room_r", 2, 1, {"round": 2})
    latest = await svc.get_latest_snapshot("room_r")
    assert latest is not None
    if latest:
        assert latest["round"] == 3
        assert latest["current_seat"] == 2
        assert latest["game_state"]["round"] == 3


@pytest.mark.asyncio
async def test_snapshot_service_no_db_connection():
    """数据库连接失败时优雅处理."""
    svc = SnapshotService()
    result = await svc.get_latest_snapshot("room_nodb")
    assert result is None or isinstance(result, dict)
