from dataclasses import dataclass
from typing import Any


class EventContent:
    """Base class for event content."""
    pass


@dataclass
class MoveEvent(EventContent):
    from_coord: int
    to_coord: int


@dataclass
class AttackEvent(EventContent):
    from_coord: int
    to_coord: int


@dataclass
class SurrenderEvent(EventContent):
    seat: int


@dataclass
class SwitchPhaseEvent(EventContent):
    pass


@dataclass
class EndTurnEvent(EventContent):
    pass


@dataclass
class InitEvent(EventContent):
    pass


@dataclass
class SpawnEvent(EventContent):
    coord: int
    params: dict


@dataclass
class UpdateEvent(EventContent):
    coord: int
    params: dict


@dataclass
class RemoveEvent(EventContent):
    coord: int


@dataclass
class ReconnectEvent(EventContent):
    coord: int


@dataclass
class DisconnectEvent(EventContent):
    coord: int


@dataclass
class CutOffJudgeEvent(EventContent):
    coord: int


@dataclass
class ForceClearEvent(EventContent):
    seat: int


@dataclass
class VictoryJudgeEvent(EventContent):
    pass


@dataclass
class Event:
    level: int  # 1-4
    content: EventContent
