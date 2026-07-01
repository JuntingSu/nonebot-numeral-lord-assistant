import pytest
from app.game.battlefield import (
    Battlefield, Tile, Terrain, TerrainType, Soldier, Force, GameState,
)


# =========== 10.1 战场初始化 ===========

def test_battlefield_create():
    """创建战场布局."""
    bf = Battlefield(rows=3, cols=5)
    assert bf.rows == 3
    assert bf.cols == 5
    assert len(bf.tiles) == 15
    for tile in bf.tiles:
        assert tile.coordinate == bf.tiles.index(tile)
        assert tile.terrain.name == "plain"


def test_battlefield_load_from_map_data(sample_map_data):
    """从地图 JSON 加载战场."""
    bf = Battlefield(rows=sample_map_data["width"], cols=sample_map_data["length"])
    bf.load_from_map_data(sample_map_data, sample_map_data["player_num"])
    # 验证据点
    strongholds = [t for t in bf.tiles if t.terrain.is_stronghold]
    assert len(strongholds) == 2
    # 验证初始兵
    assert bf.tiles[0].soldier is not None
    assert bf.tiles[0].soldier.owner == 1
    assert bf.tiles[0].soldier.strength == 3
    assert bf.tiles[4].soldier is not None
    assert bf.tiles[4].soldier.owner == 2


# =========== 10.2 地形属性 ===========

def test_terrain_connectivity():
    """各地形的 connectivity 属性."""
    t_plain = Terrain(name="plain", connectivity="connectable")
    assert t_plain.connectivity == "connectable"

    t_stronghold = Terrain(name="stronghold", connectivity="connectable", is_stronghold=True)
    assert t_stronghold.connectivity == "connectable"
    assert t_stronghold.is_stronghold is True

    t_mountain = Terrain(name="mountain", connectivity="half_cut")
    assert t_mountain.connectivity == "half_cut"

    t_ocean = Terrain(name="ocean", connectivity="full_cut")
    assert t_ocean.connectivity == "full_cut"

    t_void = Terrain(name="void", connectivity="full_cut")
    assert t_void.connectivity == "full_cut"


def test_terrain_counter_attacks():
    """各据点/地形的反击次数."""
    t_stronghold = Terrain(name="stronghold", connectivity="connectable", is_stronghold=True, counter_attacks=2)
    assert t_stronghold.counter_attacks == 2

    t_plain = Terrain(name="plain", connectivity="connectable", counter_attacks=1)
    assert t_plain.counter_attacks == 1


# =========== 10.3 据点初始兵 ===========

def test_stronghold_initial_soldier(sample_map_data):
    """据点初始兵正确."""
    bf = Battlefield(rows=sample_map_data["width"], cols=sample_map_data["length"])
    bf.load_from_map_data(sample_map_data, sample_map_data["player_num"])
    assert bf.tiles[0].soldier.owner == 1
    assert bf.tiles[0].soldier.strength == 3
    assert bf.tiles[4].soldier.owner == 2
    assert bf.tiles[4].soldier.strength == 3


# =========== Tile 操作 ===========

def test_get_tile_valid():
    """获取坐标对应的地块."""
    bf = Battlefield(rows=3, cols=5)
    tile = bf.get_tile(7)
    assert tile.coordinate == 7


def test_get_tile_invalid():
    """越界坐标返回 None."""
    bf = Battlefield(rows=3, cols=5)
    tile = bf.get_tile(100)
    assert tile is None


def test_set_and_get_soldier():
    """设置和读取地块兵."""
    bf = Battlefield(rows=3, cols=5)
    soldier = Soldier(owner=1, troop_type="connected", strength=5)
    bf.set_soldier(7, soldier)
    assert bf.get_soldier(7) is soldier
    assert bf.get_soldier(7).owner == 1
    assert bf.get_soldier(7).strength == 5


def test_remove_soldier():
    """移除地块兵."""
    bf = Battlefield(rows=3, cols=5)
    soldier = Soldier(owner=1, troop_type="connected", strength=5)
    bf.set_soldier(7, soldier)
    bf.set_soldier(7, None)
    assert bf.get_soldier(7) is None


def test_get_strongholds_for_force(sample_map_data):
    """获取某势力的所有据点坐标."""
    bf = Battlefield(rows=sample_map_data["width"], cols=sample_map_data["length"])
    bf.load_from_map_data(sample_map_data, sample_map_data["player_num"])
    seats = bf.get_strongholds_for_force(1)
    assert 0 in seats
    assert 4 not in seats


def test_stronghold_count_after_init(sample_map_data):
    """初始化后各势力据点数正确."""
    bf = Battlefield(rows=sample_map_data["width"], cols=sample_map_data["length"])
    bf.load_from_map_data(sample_map_data, sample_map_data["player_num"])
    # 势力1 有一个据点 (coord 0), 势力2 有一个据点 (coord 4)
    count_1 = len(bf.get_strongholds_for_force(1))
    count_2 = len(bf.get_strongholds_for_force(2))
    assert count_1 == 1
    assert count_2 == 1


# =========== Force / GameState ===========

def test_force_create():
    """创建势力."""
    f = Force(seat=1, team=1, name="Red", player_id=42, flag=1001)
    assert f.seat == 1
    assert f.alive is True
    assert f.points == 0
    assert f.stronghold_count == 0


def test_game_state_initial():
    """GameState 初始值正确."""
    gs = GameState()
    assert gs.round == 1
    assert gs.current_seat == 1
    assert gs.current_phase == "prepare"
    assert gs.events == []


def test_game_state_get_force():
    """获取势力."""
    gs = GameState()
    f1 = Force(seat=1, team=1, name="Red")
    f2 = Force(seat=2, team=2, name="Blue")
    gs.forces = [f1, f2]
    assert gs.get_force_by_seat(1) is f1
    assert gs.get_force_by_seat(2) is f2
    assert gs.get_force_by_seat(99) is None


def test_game_state_count_alive():
    """统计存活势力数."""
    gs = GameState()
    gs.forces = [
        Force(seat=1, team=1, alive=True),
        Force(seat=2, team=2, alive=True),
        Force(seat=3, team=3, alive=False),
    ]
    assert gs.count_alive_forces() == 2


def test_game_state_get_winner():
    """判定获胜队伍."""
    gs = GameState()
    gs.forces = [
        Force(seat=1, team=1, alive=True),
        Force(seat=2, team=1, alive=True),
        Force(seat=3, team=2, alive=False),
    ]
    winner = gs.get_winner_team()
    # 只剩队伍1存活
    assert winner == 1


def test_game_state_no_winner_yet():
    """多队伍存活时无胜者."""
    gs = GameState()
    gs.forces = [
        Force(seat=1, team=1, alive=True),
        Force(seat=2, team=2, alive=True),
    ]
    assert gs.get_winner_team() is None


def test_game_state_to_dict(sample_map_data):
    """GameState.to_dict() 返回可序列化字典."""
    gs = GameState()
    bf = Battlefield(rows=3, cols=5)
    bf.load_from_map_data(sample_map_data, 2)
    gs.battlefield = bf
    d = gs.to_dict()
    assert "round" in d
    assert "currentSeat" in d
    assert "currentPhase" in d
    assert "battlefield" in d
    assert "forces" in d
    assert "events" in d
    assert len(d["forces"]) >= 0
    assert isinstance(d["battlefield"], list)


def test_battlefield_to_dict():
    """战场序列化为可 JSON 传输的格式."""
    bf = Battlefield(rows=3, cols=5)
    d = bf.to_dict()
    assert isinstance(d, list)
    assert len(d) == 15
    # 每个元素 [terrain_name, {owner, strength, ...}]
    for entry in d:
        assert isinstance(entry, (list, dict))
        if isinstance(entry, list):
            assert len(entry) == 2
            assert isinstance(entry[0], str)
            assert isinstance(entry[1], dict)
            assert "owner" in entry[1]
            assert "strength" in entry[1]


def test_terrain_default_values():
    """地形默认值."""
    t = Terrain(name="plain", connectivity="connectable")
    assert t.is_stronghold is False
    assert t.deactivation == 1
    assert t.counter_attacks == 1


def test_terrain_stronghold_defaults():
    """据点默认有较高的反击次数."""
    t = Terrain(name="stronghold", connectivity="connectable", is_stronghold=True, counter_attacks=2)
    assert t.is_stronghold is True
    assert t.counter_attacks == 2
