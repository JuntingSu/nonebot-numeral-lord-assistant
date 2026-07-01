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
from dataclasses import dataclass, field
from typing import Optional, Any

terrain_props = {
    "plain": {"connectivity": "connectable", "is_stronghold": False, "counter_attacks": 1},
    "stronghold": {"connectivity": "connectable", "is_stronghold": True, "counter_attacks": 2},
    "mountain": {"connectivity": "half_cut", "is_stronghold": False, "counter_attacks": 1},
    "ocean": {"connectivity": "full_cut", "is_stronghold": False, "counter_attacks": 0},
    "void": {"connectivity": "full_cut", "is_stronghold": False, "counter_attacks": 0},
}


@dataclass
class Terrain:
    name: str
    connectivity: str
    is_stronghold: bool = False
    deactivation: int = 1
    counter_attacks: int = 1


@dataclass
class Soldier:
    owner: int
    troop_type: str = "disconnected"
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


@dataclass
class GameState:
    round: int = 1
    current_seat: int = 1
    current_phase: str = "prepare"
    battlefield: Any = None
    forces: list = field(default_factory=list)
    events: list = field(default_factory=list)

    def get_force_by_seat(self, seat: int) -> Optional[Force]:
        for f in self.forces:
            if f.seat == seat:
                return f
        return None

    def count_alive_forces(self) -> int:
        return sum(1 for f in self.forces if f.alive)

    def get_alive_seats(self) -> list[int]:
        return [f.seat for f in self.forces if f.alive]

    def get_winner_team(self) -> Optional[int]:
        alive = [f for f in self.forces if f.alive]
        if len(alive) == 0:
            return None
        teams = set(f.team for f in alive)
        return list(teams)[0] if len(teams) == 1 else None

    def to_dict(self) -> dict:
        return {
            "round": self.round,
            "currentSeat": self.current_seat,
            "currentPhase": self.current_phase,
            "battlefield": self.battlefield.to_dict() if self.battlefield else [],
            "forces": [{"seat": f.seat, "alive": f.alive, "team": f.team, "name": f.name,
                        "points": f.points, "strongholdCount": f.stronghold_count, "connectedCount": 0}
                       for f in self.forces],
            "events": self.events,
        }


class Battlefield:
    def __init__(self, rows: int, cols: int):
        self.rows = rows
        self.cols = cols
        self.tiles: list[Tile] = [
            Tile(coordinate=i, terrain=Terrain(name="plain", connectivity="connectable"))
            for i in range(rows * cols)
        ]

    def get_tile(self, coord: int) -> Optional[Tile]:
        if 0 <= coord < len(self.tiles):
            return self.tiles[coord]
        return None

    def get_soldier(self, coord: int) -> Optional[Soldier]:
        t = self.get_tile(coord)
        return t.soldier if t else None

    def set_soldier(self, coord: int, soldier: Optional[Soldier]):
        t = self.get_tile(coord)
        if t:
            t.soldier = soldier

    def get_strongholds_for_force(self, seat: int) -> list[int]:
        return [t.coordinate for t in self.tiles
                if t.terrain.is_stronghold and t.soldier and t.soldier.owner == seat]

    def load_from_map_data(self, map_data: dict, player_count: int):
        bf_data = map_data.get("battlefield", [])
        for i, entry in enumerate(bf_data):
            if i >= len(self.tiles):
                break
            if isinstance(entry, list) and len(entry) >= 2:
                tname = entry[0]
                props = entry[1]
                tp = terrain_props.get(tname, terrain_props["plain"])
                self.tiles[i].terrain = Terrain(
                    name=tname,
                    connectivity=tp["connectivity"],
                    is_stronghold=tp["is_stronghold"],
                    counter_attacks=tp["counter_attacks"],
                )
                owner = props.get("owner", 0)
                strength = props.get("strength", 0)
                if owner > 0:
                    self.tiles[i].soldier = Soldier(
                        owner=owner, strength=strength, troop_type="connected"
                    )

    def to_dict(self) -> list:
        result = []
        for t in self.tiles:
            s = t.soldier
            result.append([
                t.terrain.name,
                {
                    "owner": s.owner if s else 0,
                    "strength": s.strength if s else 0,
                    "troop_type": s.troop_type if s else "",
                    "mobility": s.mobility if s else False,
                },
            ])
        return result
