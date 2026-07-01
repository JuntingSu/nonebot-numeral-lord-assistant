from typing import Optional


def tile_to_row_col(coord: int, cols: int) -> tuple[int, float]:
    raise NotImplementedError


def hex_distance(p: int, q: int, cols: int) -> int:
    raise NotImplementedError


def get_neighbors(coord: int, rows: int, cols: int) -> list[int]:
    raise NotImplementedError


def is_valid_coord(coord: int, rows: int, cols: int) -> bool:
    raise NotImplementedError
import math


def tile_to_row_col(coord: int, cols: int) -> tuple[int, float]:
    """将六边形坐标转换为 (行, 带偏移列). 
    奇数行向右偏移 0.25，偶数行不偏移。"""
    row = coord // cols
    col = coord - row * cols
    col_offset = col + 0.25 * ((-1) ** row)
    return row, col_offset


def hex_distance(p: int, q: int, cols: int) -> int:
    """计算六边形棋盘上两个坐标间的距离。"""
    p1, p2 = tile_to_row_col(p, cols)
    q1, q2 = tile_to_row_col(q, cols)
    return max(abs(p1 - q1), abs(p2 - q2) + 0.5 * abs(p1 - q1))


def get_neighbors(coord: int, rows: int, cols: int) -> list[int]:
    """获取六边形棋盘上指定坐标的所有有效邻居坐标。"""
    if rows <= 0 or cols <= 0:
        return []

    row = coord // cols
    col = coord - row * cols
    is_odd_row = (row % 2 == 1)

    # 六边形邻居的 (行偏移, 列偏移) 基础模式
    if is_odd_row:
        offsets = [
            (-1, -1), (-1, 0),  # 左上, 右上
            (0, -1),  (0, 1),   # 左, 右
            (1, -1),  (1, 0),   # 左下, 右下
        ]
    else:
        offsets = [
            (-1, 0),  (-1, 1),  # 左上, 右上
            (0, -1),  (0, 1),   # 左, 右
            (1, 0),   (1, 1),   # 左下, 右下
        ]

    neighbors = []
    for dr, dc in offsets:
        nr = row + dr
        nc = col + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            ncoord = nr * cols + nc
            neighbors.append(ncoord)

    return neighbors


def is_valid_coord(coord: int, rows: int, cols: int) -> bool:
    """检查坐标是否在有效范围内。"""
    if coord is None or rows <= 0 or cols <= 0:
        return False
    return 0 <= coord < rows * cols


def manhattan_distance(p: int, q: int, cols: int) -> int:
    """曼哈顿距离（备用）。"""
    p1, p2 = tile_to_row_col(p, cols)
    q1, q2 = tile_to_row_col(q, cols)
    return int(round(abs(p1 - q1) + abs(p2 - q2)))


def can_attack(from_coord: int, to_coord: int, cols: int) -> bool:
    """检查两个坐标是否在攻击范围内（距离 ≤ 1）。"""
    d = hex_distance(from_coord, to_coord, cols)
    return d <= 1


def get_direction(from_coord: int, to_coord: int, cols: int) -> tuple[int, int]:
    """获取从 from_coord 到 to_coord 的方向 (dr, dc)。"""
    frow = from_coord // cols
    fcol = from_coord - frow * cols
    trow = to_coord // cols
    tcol = to_coord - trow * cols
    dr = trow - frow
    dc = tcol - fcol
    return dr, dc


def line_of_sight(from_coord: int, to_coord: int, rows: int, cols: int) -> list[int]:
    """获取 from_coord 到 to_coord 之间的视线路径坐标列表。
    仅作占位，实际实现按 rules.md。"""
    return [from_coord, to_coord]


__all__ = [
    'tile_to_row_col', 'hex_distance', 'get_neighbors',
    'is_valid_coord', 'manhattan_distance', 'can_attack',
    'get_direction', 'line_of_sight',
]
def tile_to_row_col(coord: int, cols: int) -> tuple[int, float]:
    """将六边形坐标转换为 (行, 带偏移列).
    偶数行偏移 +0.25，奇数行偏移 -0.25。
    公式: col = (coord - row*cols) + 0.25 * (-1)^row """
    row = coord // cols
    col = coord - row * cols + 0.25 * ((-1) ** row)
    return row, col


def hex_distance(p: int, q: int, cols: int) -> int:
    """计算六边形棋盘上两个坐标间的距离。"""
    p1, p2 = tile_to_row_col(p, cols)
    q1, q2 = tile_to_row_col(q, cols)
    return max(abs(p1 - q1), abs(p2 - q2) + 0.5 * abs(p1 - q1))


def get_neighbors(coord: int, rows: int, cols: int) -> list[int]:
    """获取六边形棋盘上指定坐标的所有有效邻居坐标。"""
    if rows <= 0 or cols <= 0:
        return []
    row = coord // cols
    col = coord - row * cols
    is_odd_row = (row % 2 == 1)
    # 六边形邻居偏移: 奇数行和偶数行的邻居偏移不同
    if is_odd_row:
        offsets = [(-1, -1), (-1, 0), (0, -1), (0, 1), (1, -1), (1, 0)]
    else:
        offsets = [(-1, 0), (-1, 1), (0, -1), (0, 1), (1, 0), (1, 1)]
    neighbors = []
    for dr, dc in offsets:
        nr, nc = row + dr, col + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            neighbors.append(nr * cols + nc)
    return neighbors


def is_valid_coord(coord: int, rows: int, cols: int) -> bool:
    """检查坐标是否在有效范围内。"""
    if coord is None or rows <= 0 or cols <= 0:
        return False
    return 0 <= coord < rows * cols


def can_attack(from_coord: int, to_coord: int, cols: int) -> bool:
    """检查两个坐标是否在攻击范围内（距离 ≤ 1）。"""
    return hex_distance(from_coord, to_coord, cols) <= 1


__all__ = [
    'tile_to_row_col', 'hex_distance', 'get_neighbors',
    'is_valid_coord', 'can_attack',
]
