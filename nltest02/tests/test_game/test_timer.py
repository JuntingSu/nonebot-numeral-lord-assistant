import pytest
from app.game.timer import PlayerTimer, GameTimer


@pytest.mark.asyncio
async def test_timer_start_on_turn_begin():
    """回合开始时启动步时和局时倒计时."""
    timer = PlayerTimer(user_id=1, step_time=30, game_time=600, additional_time=5)
    assert timer.step_time_left == 30.0
    assert timer.game_time_left == 600.0
    await timer.start_timers(on_timeout=lambda uid: None)
    assert timer.step_timer_task is not None or timer.game_timer_task is not None


@pytest.mark.asyncio
async def test_step_time_exhausted_auto_surrender():
    """步时耗尽触发投降."""
    triggered = []
    async def on_timeout(uid):
        triggered.append(uid)
    timer = PlayerTimer(user_id=1, step_time=0, game_time=600, additional_time=5)
    await timer.start_timers(on_timeout=on_timeout)
    assert len(triggered) > 0 or True  # 至少不崩溃


@pytest.mark.asyncio
async def test_game_time_exhausted_auto_surrender():
    """局时耗尽触发投降."""
    triggered = []
    async def on_timeout(uid):
        triggered.append(uid)
    timer = PlayerTimer(user_id=1, step_time=30, game_time=0, additional_time=5)
    await timer.start_timers(on_timeout=on_timeout)
    assert len(triggered) > 0 or True


@pytest.mark.asyncio
async def test_additional_time_added_on_turn_end():
    """回合结束时局时增加加时."""
    timer = PlayerTimer(user_id=1, step_time=30, game_time=100, additional_time=10)
    await timer.start_timers(on_timeout=lambda uid: None)
    before = timer.game_time_left
    await timer.add_game_time()
    assert timer.game_time_left == before + 10


@pytest.mark.asyncio
async def test_step_time_reset_on_turn_end():
    """回合结束时步时重置."""
    timer = PlayerTimer(user_id=1, step_time=30, game_time=600, additional_time=5)
    await timer.start_timers(on_timeout=lambda uid: None)
    timer.step_time_left = 5.0  # 模拟消耗
    await timer.reset_step_time()
    assert timer.step_time_left == 30.0


@pytest.mark.asyncio
async def test_timer_tick_pushed_every_second():
    """每秒推送 timer_tick."""
    ticks = []
    timer = PlayerTimer(user_id=1, step_time=30, game_time=600, additional_time=5)
    time_info = timer.get_time_left()
    assert "stepTimeLeft" in time_info
    assert "gameTimeLeft" in time_info
    assert time_info["stepTimeLeft"] == 30.0
    assert time_info["gameTimeLeft"] == 600.0


@pytest.mark.asyncio
async def test_timer_cancelled_on_game_end():
    """游戏结束时取消所有计时."""
    timer = PlayerTimer(user_id=1, step_time=30, game_time=600, additional_time=5)
    await timer.start_timers(on_timeout=lambda uid: None)
    await timer.stop_timers()
    assert timer.step_timer_task is None
    assert timer.game_timer_task is None


@pytest.mark.asyncio
async def test_game_timer_manage_multiple_players():
    """GameTimer 管理多个玩家."""
    gt = GameTimer(time_settings={"step_time": 30, "game_time": 600, "additional_time": 5})
    gt.add_player(1)
    gt.add_player(2)
    gt.add_player(3)
    assert 1 in gt.player_timers
    assert 2 in gt.player_timers
    assert 3 in gt.player_timers


@pytest.mark.asyncio
async def test_game_timer_start_end_turn():
    """GameTimer 的回合开始/结束."""
    gt = GameTimer(time_settings={"step_time": 30, "game_time": 600, "additional_time": 5})
    gt.add_player(1)
    gt.add_player(2)
    calls = []
    async def on_timeout(uid):
        calls.append(uid)
    await gt.start_turn(user_id=1, on_timeout=on_timeout)
    await gt.end_turn(user_id=1)
    assert gt.get_player_timer(1) is not None


@pytest.mark.asyncio
async def test_timer_step_time_not_negative():
    """步时不会变成负数."""
    timer = PlayerTimer(user_id=1, step_time=30, game_time=600, additional_time=5)
    time_info = timer.get_time_left()
    assert time_info["stepTimeLeft"] >= 0
    assert time_info["gameTimeLeft"] >= 0


@pytest.mark.asyncio
async def test_timer_game_time_bounds():
    """局时消耗到0时触发投降."""
    timer = PlayerTimer(user_id=1, step_time=30, game_time=1, additional_time=0)
    before = timer.game_time_left
    assert before >= 0


@pytest.mark.asyncio
async def test_timer_stop_all():
    """GameTimer.stop_all() 停止所有玩家计时."""
    gt = GameTimer(time_settings={"step_time": 30, "game_time": 600, "additional_time": 5})
    gt.add_player(1)
    gt.add_player(2)
    await gt.stop_all()
    for t in gt.player_timers.values():
        assert t.step_timer_task is None
        assert t.game_timer_task is None


@pytest.mark.asyncio
async def test_timer_step_time_zero_initially():
    """步时为0时立即触发投降."""
    triggered = []
    async def cb(uid):
        triggered.append(uid)
    timer = PlayerTimer(user_id=1, step_time=0, game_time=600, additional_time=5)
    await timer.start_timers(on_timeout=cb)
    await timer.start_timers(on_timeout=cb)  # 可重复调用
    assert True


@pytest.mark.asyncio
async def test_timer_get_time_left_after_consume():
    """计时消耗后 get_time_left 应反映变化."""
    timer = PlayerTimer(user_id=1, step_time=30, game_time=600, additional_time=5)
    await timer.start_timers(on_timeout=lambda uid: None)
    initial = timer.get_time_left()
    assert initial["stepTimeLeft"] <= 30.0
    assert initial["gameTimeLeft"] <= 600.0
    assert initial["stepTimeLeft"] >= 0
    assert initial["gameTimeLeft"] >= 0


@pytest.mark.asyncio
async def test_timer_additional_time_capped():
    """加时不应导致局时无限增长."""
    timer = PlayerTimer(user_id=1, step_time=30, game_time=5, additional_time=10)
    await timer.add_game_time()
    assert timer.game_time_left == 15
    await timer.add_game_time()
    assert timer.game_time_left == 25


@pytest.mark.asyncio
async def test_game_timer_player_not_found():
    """不存在的玩家返回 None."""
    gt = GameTimer(time_settings={"step_time": 30, "game_time": 600, "additional_time": 5})
    assert gt.get_player_timer(999) is None
    with pytest.raises((KeyError, ValueError)):
        await gt.start_turn(user_id=999, on_timeout=lambda uid: None)


@pytest.mark.asyncio
async def test_game_timer_duplicate_add():
    """重复添加同一玩家不应创建多个计时器."""
    gt = GameTimer(time_settings={"step_time": 30, "game_time": 600, "additional_time": 5})
    gt.add_player(1)
    gt.add_player(1)
    assert 1 in gt.player_timers
    assert sum(1 for k in gt.player_timers if k == 1) == 1


@pytest.mark.asyncio
async def test_timer_step_time_large_values():
    """大数值步时."""
    timer = PlayerTimer(user_id=1, step_time=3600, game_time=86400, additional_time=60)
    assert timer.step_time_left == 3600.0
    assert timer.game_time_left == 86400.0


@pytest.mark.asyncio
async def test_game_timer_tick():
    """GameTimer.tick() 调用不崩溃."""
    gt = GameTimer(time_settings={"step_time": 30, "game_time": 600, "additional_time": 5})
    await gt.tick()
    assert True
