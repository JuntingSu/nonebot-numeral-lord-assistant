from typing import Optional


class PlayerTimer:
    """Stub — per-player turn/game timer."""

    def __init__(self, user_id: int, step_time: int, game_time: int, additional_time: int):
        self.user_id = user_id
        self.step_time = step_time
        self.game_time = game_time
        self.additional_time = additional_time
        self.step_time_left: float = float(step_time)
        self.game_time_left: float = float(game_time)
        self.step_timer_task = None
        self.game_timer_task = None

    async def start_timers(self, on_timeout):
        raise NotImplementedError

    async def stop_timers(self):
        raise NotImplementedError

    async def reset_step_time(self):
        raise NotImplementedError

    async def add_game_time(self):
        raise NotImplementedError

    def get_time_left(self) -> dict:
        raise NotImplementedError


class GameTimer:
    """Stub — manages all PlayerTimers for a game."""

    def __init__(self, time_settings: dict):
        self.time_settings = time_settings
        self.player_timers: dict[int, PlayerTimer] = {}

    def add_player(self, user_id: int):
        raise NotImplementedError

    def get_player_timer(self, user_id: int) -> Optional[PlayerTimer]:
        raise NotImplementedError

    async def start_turn(self, user_id: int, on_timeout):
        raise NotImplementedError

    async def end_turn(self, user_id: int):
        raise NotImplementedError

    async def stop_all(self):
        raise NotImplementedError

    async def tick(self):
        raise NotImplementedError

    async def surrender_on_timeout(self, user_id: int):
        raise NotImplementedError
import asyncio
from typing import Optional, Callable


class PlayerTimer:
    def __init__(self, user_id: int, step_time: int, game_time: int, additional_time: int):
        self.user_id = user_id
        self.step_time = step_time
        self.game_time = game_time
        self.additional_time = additional_time
        self.step_time_left: float = float(step_time)
        self.game_time_left: float = float(game_time)
        self.step_timer_task: Optional[asyncio.Task] = None
        self.game_timer_task: Optional[asyncio.Task] = None
        self._on_timeout = None

    async def _step_timer_loop(self):
        try:
            while self.step_time_left > 0:
                await asyncio.sleep(0.1)
                self.step_time_left = max(0, self.step_time_left - 0.1)
            if self._on_timeout:
                if asyncio.iscoroutinefunction(self._on_timeout):
                    await self._on_timeout(self.user_id)
        except asyncio.CancelledError:
            pass

    async def _game_timer_loop(self):
        try:
            while self.game_time_left > 0:
                await asyncio.sleep(0.1)
                self.game_time_left = max(0, self.game_time_left - 0.1)
            if self._on_timeout:
                if asyncio.iscoroutinefunction(self._on_timeout):
                    await self._on_timeout(self.user_id)
        except asyncio.CancelledError:
            pass

    async def start_timers(self, on_timeout):
        self._on_timeout = on_timeout
        await self.stop_timers()
        if self.step_time_left > 0:
            self.step_timer_task = asyncio.create_task(self._step_timer_loop())
        if self.game_time_left > 0:
            self.game_timer_task = asyncio.create_task(self._game_timer_loop())

    async def stop_timers(self):
        if self.step_timer_task:
            self.step_timer_task.cancel()
            self.step_timer_task = None
        if self.game_timer_task:
            self.game_timer_task.cancel()
            self.game_timer_task = None

    async def reset_step_time(self):
        self.step_time_left = float(self.step_time)
        if self._on_timeout:
            await self.start_timers(self._on_timeout)

    async def add_game_time(self):
        self.game_time_left += self.additional_time

    def get_time_left(self) -> dict:
        return {"stepTimeLeft": max(0, self.step_time_left), "gameTimeLeft": max(0, self.game_time_left)}


class GameTimer:
    def __init__(self, time_settings: dict):
        self.time_settings = time_settings
        self.player_timers: dict[int, PlayerTimer] = {}

    def add_player(self, user_id: int):
        if user_id not in self.player_timers:
            self.player_timers[user_id] = PlayerTimer(
                user_id=user_id,
                step_time=self.time_settings.get("step_time", 30),
                game_time=self.time_settings.get("game_time", 600),
                additional_time=self.time_settings.get("additional_time", 5),
            )

    def get_player_timer(self, user_id: int) -> Optional[PlayerTimer]:
        return self.player_timers.get(user_id)

    async def start_turn(self, user_id: int, on_timeout):
        pt = self.get_player_timer(user_id)
        if not pt:
            raise KeyError(f"player timer not found for {user_id}")
        await pt.start_timers(on_timeout)

    async def end_turn(self, user_id: int):
        pt = self.get_player_timer(user_id)
        if pt:
            await pt.stop_timers()
            await pt.reset_step_time()
            await pt.add_game_time()

    async def stop_all(self):
        for pt in self.player_timers.values():
            await pt.stop_timers()

    async def tick(self):
        pass

    async def surrender_on_timeout(self, user_id: int):
        pass
