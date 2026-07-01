from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Any


class TerrainType(Enum):
    PLAIN = "plain"
    STRONGHOLD = "stronghold"
    MOUNTAIN = "mountain"
    OCEAN = "ocean"
    VOID = "void"


@dataclass
class Terrain:
    name: str
    connectivity: str  # full_cut / half_cut / connectable / full_connect
    is_stronghold: bool = False
    deactivation: int = 1  # 失活性
    counter_attacks: int = 1  # 反击次数


@dataclass
class Soldier:
    owner: int
    troop_type: str = "disconnected"  # "connected" | "disconnected"
    strength: int = 1
    mobility: bool = False
    counter_attacks: int = 0


@dataclass
class Tile:
    coordinate: int
    terrain: Terrain
    soldier: Optional[Soldier] = None


@dataclass
class Force:
    seat: int
    alive: bool = True
    team: int = 1
    name: str = ""
    player_id: Optional[int] = None
    flag: int = 1001
    stronghold_count: int = 0
    points: int = 0
    computer: int = 255


class Battlefield:
    """Stub — battlefield (grid of tiles)."""

    def __init__(self, rows: int, cols: int):
        self.rows = rows
        self.cols = cols
        self.tiles: list[Tile] = [Tile(coordinate=i, terrain=Terrain(name="plain", connectivity="connectable")) for i in range(rows * cols)]

    def get_tile(self, coord: int) -> Tile:
        raise NotImplementedError

    def get_soldier(self, coord: int) -> Optional[Soldier]:
        raise NotImplementedError

    def set_soldier(self, coord: int, soldier: Optional[Soldier]):
        raise NotImplementedError

    def get_strongholds_for_force(self, seat: int) -> list[int]:
        raise NotImplementedError

    def load_from_map_data(self, map_data: dict, player_count: int):
        raise NotImplementedError

    def to_dict(self) -> dict:
        raise NotImplementedError


@dataclass
class GameState:
    round: int = 1
    current_seat: int = 1
    current_phase: str = "prepare"  # prepare / action / add_point / end
    battlefield: Battlefield = None
    forces: list[Force] = field(default_factory=list)
    events: list = field(default_factory=list)

    def to_dict(self) -> dict:
        raise NotImplementedError

    def get_force_by_seat(self, seat: int) -> Optional[Force]:
        raise NotImplementedError

    def count_alive_forces(self) -> int:
        raise NotImplementedError

    def get_alive_seats(self) -> list[int]:
        raise NotImplementedError

    def get_winner_team(self) -> Optional[int]:
        raise NotImplementedError
