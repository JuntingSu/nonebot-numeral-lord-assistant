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
