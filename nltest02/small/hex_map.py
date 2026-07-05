class Map:
    """尖顶六边形网格地图。
    
    地图行从下向上编号 1,2,...,row，列从左到右编号 1,2,...,column。
    编号从下到上、从左到右依次递增，一行填满才进入第二行。
    偶数行（地图行号 2,4,6...）中与奇数行同列的地块，永远在奇数行右面。
    """
    
    def __init__(self, row: int, column: int):
        self.row = row
        self.column = column
        # field[0][*] 对应第 1 行（最底行）
        self.field = [
            [r * column + c + 1 for c in range(column)]
            for r in range(row)
        ]
    
    def select(self, coord: int, sel_row: int, sel_col: int) -> list[int]:
        """以 coord 作为区域左下角地块，选择 sel_row 行、sel_col 列的格子。
        
        选中区域遵循六边形网格偏移规则：
        偶数行的起始列 = 奇数行的起始列 + 1（向右偏移）。
        如果超出地图边界，则仅选到边界为止。
        """
        r = (coord - 1) // self.column
        c = (coord - 1) % self.column
        
        result = []
        for ri in range(sel_row):
            map_r = r + ri
            if map_r >= self.row:
                break
            
            # 六边形偏移：每隔一行起始列向右挪 1
            if r % 2 == 0:  # coord 在奇数地图行（0-indexed 偶数）
                start_c = c + (ri // 2)
            else:           # coord 在偶数地图行（0-indexed 奇数）
                start_c = c + ((ri + 1) // 2)
            
            for ci in range(sel_col):
                map_c = start_c + ci
                if map_c >= self.column:
                    break
                result.append(self.field[map_r][map_c])
        
        return result


def select(coord: int, row: int, column: int, map_obj: Map) -> list[int]:
    """独立版 select 函数，转发到 Map.select 方法。"""
    return map_obj.select(coord, row, column)


def test_3x5_map():
    m = Map(3, 5)
    assert m.field[0][0] == 1, f"field[0][0] should be 1, got {m.field[0][0]}"
    assert m.field[0][1] == 2, f"field[0][1] should be 2, got {m.field[0][1]}"
    assert m.field[1][0] == 6, f"field[1][0] should be 6, got {m.field[1][0]}"
    assert m.field[2][3] == 14, f"field[2][3] should be 14, got {m.field[2][3]}"
    print("[PASS] 3x5 map init & field check")


def test_9x9_select():
    m = Map(9, 9)
    
    result = m.select(2, 1, 1)
    assert result == [2], f"select(2,1,1) expected [2], got {result}"
    print("[PASS] select(2,1,1) = [2]")
    
    result = m.select(2, 1, 2)
    assert result == [2, 3], f"select(2,1,2) expected [2,3], got {result}"
    print("[PASS] select(2,1,2) = [2,3]")
    
    result = m.select(2, 2, 2)
    assert result == [2, 3, 11, 12], f"select(2,2,2) expected [2,3,11,12], got {result}"
    print("[PASS] select(2,2,2) = [2,3,11,12]")
    
    result = m.select(11, 2, 2)
    assert result == [11, 12, 21, 22], f"select(11,2,2) expected [11,12,21,22], got {result}"
    print("[PASS] select(11,2,2) = [11,12,21,22]")
    
    result = m.select(17, 2, 3)
    assert result == [17, 18, 27], f"select(17,2,3) expected [17,18,27], got {result}"
    print("[PASS] select(17,2,3) = [17,18,27]")


if __name__ == "__main__":
    test_3x5_map()
    test_9x9_select()
    print("\nAll tests passed!")
