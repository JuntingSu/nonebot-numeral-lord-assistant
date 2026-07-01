import pytest
from app.game.board import tile_to_row_col, hex_distance, get_neighbors, is_valid_coord


# =========== 5.2.1 tile_to_row_col ===========

def test_tile_to_row_col_origin():
    """坐标0 (最左下角) → row=0, col=0."""
    row, col = tile_to_row_col(0, 5)
    assert row == 0
    assert col == 0


def test_tile_to_row_col_first_row():
    """第一行 (row=0) 坐标无偏移."""
    for col_idx in range(5):
        coord = col_idx
        row, col = tile_to_row_col(coord, 5)
        assert row == 0
        assert col == col_idx


def test_tile_to_row_col_second_row_offset():
    """第二行 (row=1) 坐标有 0.25 偏移."""
    for col_idx in range(5):
        coord = 5 + col_idx
        row, col = tile_to_row_col(coord, 5)
        assert row == 1
        assert col == col_idx + 0.25


def test_tile_to_row_col_odd_row():
    """奇数行有 +0.25 偏移."""
    row, col = tile_to_row_col(13, 5)  # row=2, col=3 in a 5-col grid
    # row = 13 // 5 = 2
    # If row is even: col = 13 - 2*5 = 3
    # If row is odd: col = 3 + 0.25
    assert row == 2
    expected_col = 3 + 0.25 * ((-1) ** 2)  # (-1)^2 = 1, so +0.25 for even
    assert col == expected_col


# =========== 5.2.2 hex_distance ===========

def test_hex_distance_same_tile():
    """同一坐标距离为0."""
    d = hex_distance(0, 0, 5)
    assert d == 0


def test_hex_distance_adjacent_horizontal():
    """水平相邻格距离为1."""
    d = hex_distance(0, 1, 5)
    assert d == 1


def test_hex_distance_diagonal():
    """斜向相邻格距离为1."""
    # 在一个 kolumn 格中，一些对角线位置也是相邻的
    d = hex_distance(0, 5, 5)  # row0 col0 → row1 col0
    assert d == 1


def test_hex_distance_two_steps():
    """两步距离为2."""
    d = hex_distance(0, 2, 5)
    assert d == 2


def test_hex_distance_known_values():
    """验证多组已知距离."""
    distances = [
        (0, 4, 5, 4),     # row0 col0 → row0 col4
        (0, 10, 5, 2),    # row0 col0 → row2 col0
        (7, 12, 5, 2),    # row1 col2 → row2 col2
        (9, 13, 5, 2),    # row1 col4 → row2 col3
    ]
    for a, b, cols, expected in distances:
        d = hex_distance(a, b, cols)
        assert d == expected, f"hex_distance({a},{b},{cols}) = {d}, expected {expected}"


# =========== 5.2.3 get_neighbors ===========

def test_get_neighbors_corner():
    """角落坐标 (0,0) 的邻居数量."""
    neighbors = get_neighbors(0, 3, 5)
    # 角落格通常有 2-3 个邻居（六边形棋盘）
    assert len(neighbors) >= 2
    for n in neighbors:
        assert 0 <= n < 15  # 不越界


def test_get_neighbors_edge():
    """边缘坐标的邻居数量."""
    # 顶部边缘
    top_edge = 14  # row=2, col=4 in a 3x5 grid
    neighbors = get_neighbors(top_edge, 3, 5)
    assert len(neighbors) >= 2
    for n in neighbors:
        assert 0 <= n < 15


def test_get_neighbors_center():
    """中间坐标约有 6 个邻居."""
    center = 7  # row=1, col=2
    neighbors = get_neighbors(center, 3, 5)
    assert len(neighbors) >= 4
    for n in neighbors:
        assert 0 <= n < 15


def test_get_neighbors_no_self():
    """邻居列表不包含自身."""
    neighbors = get_neighbors(7, 3, 5)
    assert 7 not in neighbors


def test_get_neighbors_unique():
    """邻居坐标不重复."""
    neighbors = get_neighbors(6, 3, 5)
    assert len(neighbors) == len(set(neighbors))


def test_get_neighbors_all_valid():
    """所有邻居都在有效坐标范围内."""
    for coord in [0, 4, 10, 14, 6, 7, 8]:
        neighbors = get_neighbors(coord, 3, 5)
        for n in neighbors:
            assert 0 <= n < 15, f"Neighbor {n} out of bounds for coord {coord}"


def test_get_neighbors_single_row():
    """单行棋盘 (rows=1) 的邻居."""
    neighbors = get_neighbors(1, 1, 5)
    # 单行只有左右邻居
    for n in neighbors:
        assert 0 <= n < 5


def test_get_neighbors_single_col():
    """单列棋盘 (cols=1) 的邻居."""
    neighbors = get_neighbors(1, 4, 1)
    for n in neighbors:
        assert 0 <= n < 4


# =========== 5.2.5 is_valid_coord ===========

def test_is_valid_coord_positive():
    """有效坐标返回 True."""
    assert is_valid_coord(0, 3, 5) is True
    assert is_valid_coord(14, 3, 5) is True
    assert is_valid_coord(7, 3, 5) is True


def test_is_valid_coord_negative():
    """无效坐标返回 False."""
    assert is_valid_coord(-1, 3, 5) is False
    assert is_valid_coord(15, 3, 5) is False  # 越界
    assert is_valid_coord(100, 3, 5) is False
    assert is_valid_coord(0, 0, 0) is False  # 无效棋盘


def test_is_valid_coord_zero_dimensions():
    """零维度棋盘."""
    assert is_valid_coord(0, 0, 5) is False
    assert is_valid_coord(0, 3, 0) is False
    assert is_valid_coord(0, 0, 0) is False
    assert is_valid_coord(None, 3, 5) is False


def test_is_valid_coord_boundary():
    """边界值."""
    assert is_valid_coord(0, 1, 1) is True
    assert is_valid_coord(0, 1, 5) is True
    assert is_valid_coord(4, 1, 5) is True
    assert is_valid_coord(5, 1, 5) is False
    assert is_valid_coord(0, 10, 10) is True
    assert is_valid_coord(99, 10, 10) is True
    assert is_valid_coord(100, 10, 10) is False
import pytest
from app.game.board import tile_to_row_col, hex_distance, get_neighbors, is_valid_coord


# =========== 5.2.1 tile_to_row_col ===========

def test_tile_to_row_col_origin():
    """坐标0 (最左下角) → row=0, col=0.25 (偶数行偏移+0.25)."""
    row, col = tile_to_row_col(0, 5)
    assert row == 0
    assert col == 0.25


def test_tile_to_row_col_first_row():
    """第一行 (row=0) 偶数行，偏移 +0.25."""
    for col_idx in range(5):
        coord = col_idx
        row, col = tile_to_row_col(coord, 5)
        assert row == 0
        assert col == col_idx + 0.25


def test_tile_to_row_col_second_row_offset():
    """第二行 (row=1) 奇数行，偏移 -0.25."""
    for col_idx in range(5):
        coord = 5 + col_idx
        row, col = tile_to_row_col(coord, 5)
        assert row == 1
        assert col == col_idx - 0.25


def test_tile_to_row_col_odd_row():
    """第三行 (row=2) 偶数行，偏移 +0.25."""
    row, col = tile_to_row_col(13, 5)
    assert row == 2
    expected_col = 3 + 0.25 * ((-1) ** 2)
    assert col == expected_col


# =========== 5.2.2 hex_distance ===========

def test_hex_distance_same_tile():
    """同一坐标距离为0."""
    d = hex_distance(0, 0, 5)
    assert d == 0


def test_hex_distance_adjacent_horizontal():
    """水平相邻格距离为1."""
    d = hex_distance(0, 1, 5)
    assert d == 1


def test_hex_distance_diagonal():
    """斜向相邻格距离为1."""
    d = hex_distance(0, 5, 5)
    assert d == 1


def test_hex_distance_two_steps():
    """两步距离为2."""
    d = hex_distance(0, 2, 5)
    assert d == 2


def test_hex_distance_known_values():
    """验证多组已知距离."""
    distances = [
        (0, 4, 5, 4),     # row0 col0 → row0 col4
        (0, 10, 5, 2),    # row0 col0 → row2 col0
        (7, 12, 5, 1),    # row1 col2 → row2 col2 (相邻)
        (9, 13, 5, 1),    # row1 col4 → row2 col3 (相邻)
    ]
    for a, b, cols, expected in distances:
        d = hex_distance(a, b, cols)
        assert d == expected, f"hex_distance({a},{b},{cols}) = {d}, expected {expected}"


# =========== 5.2.3 get_neighbors ===========

def test_get_neighbors_corner():
    """角落坐标 (0,0) 的邻居数量."""
    neighbors = get_neighbors(0, 3, 5)
    assert len(neighbors) >= 2
    for n in neighbors:
        assert 0 <= n < 15


def test_get_neighbors_edge():
    """边缘坐标的邻居数量."""
    top_edge = 14
    neighbors = get_neighbors(top_edge, 3, 5)
    assert len(neighbors) >= 2
    for n in neighbors:
        assert 0 <= n < 15


def test_get_neighbors_center():
    """中间坐标约有 6 个邻居."""
    center = 7
    neighbors = get_neighbors(center, 3, 5)
    assert len(neighbors) >= 4
    for n in neighbors:
        assert 0 <= n < 15


def test_get_neighbors_no_self():
    """邻居列表不包含自身."""
    neighbors = get_neighbors(7, 3, 5)
    assert 7 not in neighbors


def test_get_neighbors_unique():
    """邻居坐标不重复."""
    neighbors = get_neighbors(6, 3, 5)
    assert len(neighbors) == len(set(neighbors))


def test_get_neighbors_all_valid():
    """所有邻居都在有效坐标范围内."""
    for coord in [0, 4, 10, 14, 6, 7, 8]:
        neighbors = get_neighbors(coord, 3, 5)
        for n in neighbors:
            assert 0 <= n < 15, f"Neighbor {n} out of bounds for coord {coord}"


def test_get_neighbors_single_row():
    """单行棋盘 (rows=1) 的邻居."""
    neighbors = get_neighbors(1, 1, 5)
    for n in neighbors:
        assert 0 <= n < 5


def test_get_neighbors_single_col():
    """单列棋盘 (cols=1) 的邻居."""
    neighbors = get_neighbors(1, 4, 1)
    for n in neighbors:
        assert 0 <= n < 4


# =========== 5.2.5 is_valid_coord ===========

def test_is_valid_coord_positive():
    """有效坐标返回 True."""
    assert is_valid_coord(0, 3, 5) is True
    assert is_valid_coord(14, 3, 5) is True
    assert is_valid_coord(7, 3, 5) is True


def test_is_valid_coord_negative():
    """无效坐标返回 False."""
    assert is_valid_coord(-1, 3, 5) is False
    assert is_valid_coord(15, 3, 5) is False
    assert is_valid_coord(100, 3, 5) is False
    assert is_valid_coord(0, 0, 0) is False


def test_is_valid_coord_zero_dimensions():
    """零维度棋盘."""
    assert is_valid_coord(0, 0, 5) is False
    assert is_valid_coord(0, 3, 0) is False
    assert is_valid_coord(0, 0, 0) is False
    assert is_valid_coord(None, 3, 5) is False


def test_is_valid_coord_boundary():
    """边界值."""
    assert is_valid_coord(0, 1, 1) is True
    assert is_valid_coord(0, 1, 5) is True
    assert is_valid_coord(4, 1, 5) is True
    assert is_valid_coord(5, 1, 5) is False
    assert is_valid_coord(0, 10, 10) is True
    assert is_valid_coord(99, 10, 10) is True
    assert is_valid_coord(100, 10, 10) is False
