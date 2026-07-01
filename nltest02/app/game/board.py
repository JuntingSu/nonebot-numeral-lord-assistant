from typing import Optional


def tile_to_row_col(coord: int, cols: int) -> tuple[int, float]:
    raise NotImplementedError


def hex_distance(p: int, q: int, cols: int) -> int:
    raise NotImplementedError


def get_neighbors(coord: int, rows: int, cols: int) -> list[int]:
    raise NotImplementedError


def is_valid_coord(coord: int, rows: int, cols: int) -> bool:
    raise NotImplementedError
