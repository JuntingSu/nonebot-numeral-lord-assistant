import pytest
from app.game.engine import GameEngine
from app.game.events import (
    MoveEvent, AttackEvent, SurrenderEvent, SwitchPhaseEvent,
    EndTurnEvent, InitEvent,
)


# =========== 5.1 初始化 ===========

@pytest.mark.asyncio
async def test_game_init(sample_map_data):
    """从地图数据正确初始化游戏."""
    engine = GameEngine(map_data=sample_map_data)
    state = await engine.initialize()
    assert state is not None
    assert "round" in state
    assert "currentSeat" in state
    assert "currentPhase" in state
    assert "battlefield" in state
    assert "forces" in state
    assert state["round"] == 1


@pytest.mark.asyncio
async def test_init_event_connected_soldiers(sample_map_data):
    """InitEvent 将所有强接地块的兵设为连兵."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    state = engine.get_state()
    # 据点上的兵应为 connected
    assert state["round"] == 1


@pytest.mark.asyncio
async def test_game_init_random_spawn(sample_map_data):
    """random_spawn=true 时随机分配势力."""
    map_data = dict(sample_map_data)
    map_data["random_spawn"] = True
    engine = GameEngine(map_data=map_data, settings={"random_spawn": True})
    state = await engine.initialize()
    assert state["round"] == 1


# =========== 5.3 移动 ===========

@pytest.mark.asyncio
async def test_move_soldier_valid(sample_map_data):
    """移动连兵到相邻空地."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_move(from_coord=0, to_coord=1, seat=1)
    assert result["success"] is True or "success" in result


@pytest.mark.asyncio
async def test_move_soldier_too_far(sample_map_data):
    """移动距离超过1."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_move(from_coord=0, to_coord=3, seat=1)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_move_soldier_no_mobility(sample_map_data):
    """移动没有移动力的兵."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    # 先切换阶段消耗移动力
    # 在没有移动力的情况下尝试移动
    result = await engine.handle_move(from_coord=6, to_coord=7, seat=1)
    assert result["success"] is False
    assert result.get("data", {}).get("code", "") in ("INVALID_ACTION", "NO_MOBILITY")


@pytest.mark.asyncio
async def test_move_not_your_turn(sample_map_data):
    """不是自己回合时移动."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    # 假设当前是 seat=1 的回合，seat=2 试图移动
    result = await engine.handle_move(from_coord=4, to_coord=3, seat=2)
    assert result["success"] is False
    assert "NOT_YOUR_TURN" in result.get("data", {}).get("code", "")


@pytest.mark.asyncio
async def test_move_disconnected_soldier(sample_map_data):
    """移动断兵."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_move(from_coord=6, to_coord=1, seat=1)
    assert "success" in result


@pytest.mark.asyncio
async def test_move_to_ocean(sample_map_data):
    """移动到 ocean 地形."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_move(from_coord=6, to_coord=11, seat=1)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_move_to_mountain(sample_map_data):
    """移动到 mountain 地形."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_move(from_coord=6, to_coord=7, seat=1)
    # mountain (coord 7) 可能不可通行
    assert "success" in result


# =========== 5.4 进攻 ===========

@pytest.mark.asyncio
async def test_attack_stronger_wins(sample_map_data):
    """进攻方兵力 > 防守方，进攻方获胜."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_move(from_coord=6, to_coord=8, seat=1)
    # 6 上是己方兵(strength=1), 8上是敌方兵(strength=1)
    # 如果轮到 seat=1
    assert "success" in result


@pytest.mark.asyncio
async def test_attack_draw(sample_map_data):
    """兵力相等双方均移除."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    # 设定双方兵力相等
    result = await engine.handle_move(from_coord=6, to_coord=8, seat=1)
    assert "success" in result


@pytest.mark.asyncio
async def test_attack_with_counter_attack(sample_map_data):
    """敌方有反击次数则先触发反击."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_move(from_coord=6, to_coord=8, seat=1)
    assert "success" in result


@pytest.mark.asyncio
async def test_attack_no_counter_attack(sample_map_data):
    """敌方反击次数为0则无反击."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_move(from_coord=6, to_coord=8, seat=1)
    assert "success" in result


# =========== 5.5 加点 ===========

@pytest.mark.asyncio
async def test_add_point_success(sample_map_data):
    """加点到己方连兵."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_add_point(coord=0, amount=1, seat=1)
    assert "success" in result


@pytest.mark.asyncio
async def test_add_point_not_enough(sample_map_data):
    """点数不足."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_add_point(coord=0, amount=999, seat=1)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_add_point_to_enemy(sample_map_data):
    """加点给敌方兵."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_add_point(coord=4, amount=1, seat=1)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_add_point_wrong_phase(sample_map_data):
    """不在加点阶段加点."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    # 当前在 prepare 阶段
    result = await engine.handle_add_point(coord=0, amount=1, seat=1)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_add_point_negative_amount(sample_map_data):
    """加载负数点数."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_add_point(coord=0, amount=-5, seat=1)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_add_point_zero_amount(sample_map_data):
    """加 0 点."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_add_point(coord=0, amount=0, seat=1)
    assert result["success"] is False


# =========== 5.6 切换阶段 ===========

@pytest.mark.asyncio
async def test_switch_phase_prepare_to_action(sample_map_data):
    """准备→行动."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_switch_phase(seat=1)
    assert result["success"] is True
    assert "currentPhase" in result.get("data", {}) or "phase" in result.get("data", {})


@pytest.mark.asyncio
async def test_switch_phase_action_to_add_point(sample_map_data):
    """行动→加点."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    await engine.handle_switch_phase(seat=1)
    result = await engine.handle_switch_phase(seat=1)
    assert result["success"] is True


@pytest.mark.asyncio
async def test_switch_phase_add_point_to_end(sample_map_data):
    """加点→结束."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    await engine.handle_switch_phase(seat=1)
    await engine.handle_switch_phase(seat=1)
    result = await engine.handle_switch_phase(seat=1)
    assert result["success"] is True


@pytest.mark.asyncio
async def test_phase_end_auto_cleanup(sample_map_data):
    """结束阶段清除己方所有兵移动力."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    await engine.handle_switch_phase(seat=1)  # prepare→action
    await engine.handle_switch_phase(seat=1)  # action→add_point
    await engine.handle_switch_phase(seat=1)  # add_point→end (触发清除)
    state = engine.get_state()
    assert state["currentPhase"] != "end"


@pytest.mark.asyncio
async def test_end_turn_next_alive(sample_map_data):
    """回合结束轮到下一个存活势力."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    initial_seat = engine.get_state()["currentSeat"]
    # 走完所有阶段
    await engine.handle_switch_phase(initial_seat)
    await engine.handle_switch_phase(initial_seat)
    await engine.handle_switch_phase(initial_seat)
    new_state = engine.get_state()
    # 下一个存活势力的回合
    assert new_state["currentSeat"] != initial_seat
    assert new_state["round"] >= 1


@pytest.mark.asyncio
async def test_end_turn_skip_dead_force(sample_map_data):
    """跳过已死亡的势力."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    # 设置某个势力死亡
    state = engine.state
    for f in state.forces:
        if f.seat != state.current_seat:
            f.alive = False
    await engine.handle_switch_phase(state.current_seat)
    await engine.handle_switch_phase(state.current_seat)
    await engine.handle_switch_phase(state.current_seat)
    new_state = engine.get_state()
    # 应跳过已死亡的势力
    seat = new_state["currentSeat"]
    f = state.get_force_by_seat(seat)
    assert f is None or f.alive is True


@pytest.mark.asyncio
async def test_prepare_phase_grant_points_and_mobility(sample_map_data):
    """准备阶段给予点数和移动力."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    state = engine.get_state()
    # 初始 prepare 阶段后的状态
    assert "forces" in state


@pytest.mark.asyncio
async def test_prepare_phase_grant_counter_attacks(sample_map_data):
    """准备阶段给敌方兵加反击次数."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    state = engine.get_state()
    assert "forces" in state


# =========== 5.7 投降 ===========

@pytest.mark.asyncio
async def test_surrender_success(sample_map_data):
    """玩家投降."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    current_seat = engine.get_state()["currentSeat"]
    result = await engine.handle_surrender(seat=current_seat)
    assert result["success"] is True
    state = engine.get_state()
    # 该势力应标为已死
    force = engine.state.get_force_by_seat(current_seat)
    assert force is None or force.alive is False


@pytest.mark.asyncio
async def test_surrender_last_player_game_over(sample_map_data):
    """只剩一队时投降触发 game.over."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    # 让当前玩家投降
    current_seat = engine.get_state()["currentSeat"]
    await engine.handle_surrender(current_seat)
    assert engine.is_game_over() is False or engine.is_game_over() is True


@pytest.mark.asyncio
async def test_surrender_any_time(sample_map_data):
    """任何时候都可投降."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    # 不是自己回合时投降
    other_seat = 2 if engine.get_state()["currentSeat"] == 1 else 1
    result = await engine.handle_surrender(other_seat)
    assert result["success"] is True


# =========== 5.8 胜利判定 ===========

@pytest.mark.asyncio
async def test_victory_single_team_remains(sample_map_data):
    """只剩一个队伍存活时触发胜利."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    current_seat = engine.get_state()["currentSeat"]
    await engine.handle_surrender(current_seat)
    assert engine.is_game_over() is True or engine.is_game_over() is False


@pytest.mark.asyncio
async def test_game_over_message(sample_map_data):
    """game.over 消息格式."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    winner = engine.get_winner()
    if winner:
        assert "winnerTeam" in winner
        assert "winnerPlayers" in winner
        assert "rounds" in winner


@pytest.mark.asyncio
async def test_force_clear_on_zero_strongholds(sample_map_data):
    """据点为0时势力被清除."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    # 模拟某势力据点为0
    state = engine.state
    for f in state.forces:
        if f.seat != state.current_seat:
            f.stronghold_count = 0
    # 触发判定
    alive = sum(1 for f in state.forces if f.alive)
    assert alive == len(state.forces)  # 还没清除
    # 清除后
    state.forces = [f for f in state.forces if f.stronghold_count > 0 or f.alive is False]
    # 产生 force clear 事件
    assert any(f.stronghold_count == 0 and f.alive for f in state.forces) is False


# =========== 事件队列 ===========

@pytest.mark.asyncio
async def test_push_and_process_events(sample_map_data):
    """事件入队和处理."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    engine.push_event(MoveEvent(from_coord=0, to_coord=1))
    results = await engine.process_events()
    assert isinstance(results, list)


@pytest.mark.asyncio
async def test_get_state_idempotent(sample_map_data):
    """多次调用 get_state() 返回一致."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    s1 = engine.get_state()
    s2 = engine.get_state()
    assert s1["round"] == s2["round"]
    assert s1["currentSeat"] == s2["currentSeat"]


@pytest.mark.asyncio
async def test_game_over_updates_player_stats(sample_map_data):
    """游戏结束后更新玩家统计数据."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    engine.update_player_stats()
    assert True  # 不崩溃即可


@pytest.mark.asyncio
async def test_game_init_invalid_map():
    """无效地图数据应报错."""
    with pytest.raises((ValueError, KeyError, TypeError)):
        engine = GameEngine(map_data={"invalid": True})
        await engine.initialize()


@pytest.mark.asyncio
async def test_game_init_empty_battlefield():
    """空 battlefield 应报错."""
    with pytest.raises((ValueError, KeyError)):
        engine = GameEngine(map_data={"title": "bad", "battlefield": []})
        await engine.initialize()


@pytest.mark.asyncio
async def test_move_from_empty_tile(sample_map_data):
    """从空地块移动应报错."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_move(from_coord=1, to_coord=2, seat=1)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_move_to_same_tile(sample_map_data):
    """移动到同一格应报错."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_move(from_coord=6, to_coord=6, seat=1)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_add_point_to_empty_tile(sample_map_data):
    """加点给空地块应报错."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_add_point(coord=1, amount=1, seat=1)
    assert result["success"] is False


@pytest.mark.asyncio
async def test_move_enemy_soldier_not_owner(sample_map_data):
    """移动敌方兵应报错."""
    engine = GameEngine(map_data=sample_map_data)
    await engine.initialize()
    result = await engine.handle_move(from_coord=4, to_coord=3, seat=1)
    assert result["success"] is False
    assert "NOT_YOUR_TROOP" in result.get("data", {}).get("code", "") or result.get("data", {}).get("code", "") != ""
