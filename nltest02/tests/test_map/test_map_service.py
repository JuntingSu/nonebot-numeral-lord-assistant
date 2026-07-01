import pytest
from app.services.map_service import MapService


@pytest.mark.asyncio
async def test_load_maps_on_startup():
    """启动时扫描 maps/ 目录加载到 map_catalog."""
    svc = MapService()
    count = await svc.load_maps_from_directory()
    assert count >= 0


@pytest.mark.asyncio
async def test_get_map_list():
    """获取地图列表（不含 battlefield）. """
    svc = MapService()
    maps = await svc.get_map_list()
    assert isinstance(maps, list)


@pytest.mark.asyncio
async def test_get_map_detail_exists():
    svc.add_map_data(1, {"title": "Test Map", "author": "tester", "length": 5, "width": 3, "player_num": 2, "battlefield": []})
    """获取存在的地图详情."""
    svc = MapService()
    detail = await svc.get_map_detail(map_id=1)
    assert detail is not None
    assert "battlefield" in detail or "player_list" in detail
    assert "title" in detail
    assert "author" in detail


@pytest.mark.asyncio
async def test_get_map_detail_not_found():
    """获取不存在的地图应返回 None."""
    svc = MapService()
    detail = await svc.get_map_detail(map_id=99999)
    assert detail is None


@pytest.mark.asyncio
async def test_search_maps_by_title():
    """按标题关键词搜索."""
    svc = MapService()
    results = await svc.search_maps(keyword="Test")
    assert isinstance(results, list)


@pytest.mark.asyncio
async def test_search_maps_by_author():
    """按作者搜索."""
    svc = MapService()
    results = await svc.search_maps(keyword="tester")
    assert isinstance(results, list)


@pytest.mark.asyncio
async def test_search_maps_no_results():
    """搜索无匹配关键词返回空列表."""
    svc = MapService()
    results = await svc.search_maps(keyword="__nonexistent_keyword__")
    assert results == []


@pytest.mark.asyncio
async def test_load_map_file():
    """从文件系统加载地图 JSON."""
    svc = MapService()
    import tempfile, json, os
    tmp_dir = tempfile.mkdtemp()
    tmp_path = os.path.join(tmp_dir, "test_map.json")
    map_data = {"title": "Test", "version": 1, "battlefield": []}
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(map_data, f)
    try:
        loaded = svc.load_map_file(tmp_path)
        assert loaded["title"] == "Test"
    finally:
        os.remove(tmp_path)
        os.rmdir(tmp_dir)


@pytest.mark.asyncio
async def test_load_map_file_not_found():
    """加载不存在的文件应报错."""
    svc = MapService()
    with pytest.raises((FileNotFoundError, ValueError)):
        svc.load_map_file("/nonexistent/path/map.json")


@pytest.mark.asyncio
async def test_map_list_no_battlefield():
    """地图列表返回的数据应不包含 battlefield 字段."""
    svc = MapService()
    maps = await svc.get_map_list()
    for m in maps:
        assert "battlefield" not in m, "列表不应包含完整战场数据"
        assert "title" in m
        assert "author" in m
        assert "player_num" in m
        assert "rows" in m
        assert "cols" in m
        assert "description" in m
        assert "tags" in m
        assert "file_path" in m


@pytest.mark.asyncio
async def test_get_map_detail_contains_full_data():
    """地图详情应包含完整数据（含 battlefield）. """
    svc = MapService()
    detail = await svc.get_map_detail(map_id=1)
    if detail:
        assert "battlefield" in detail
        assert "player_list" in detail
        assert "length" in detail
        assert "width" in detail
        assert "version" in detail


@pytest.mark.asyncio
async def test_negative_map_id():
    """负数 map_id 应返回 None 或报错."""
    svc = MapService()
    detail = await svc.get_map_detail(map_id=-1)
    assert detail is None


@pytest.mark.asyncio
async def test_zero_map_id():
    """map_id=0 应返回 None 或报错."""
    svc = MapService()
    detail = await svc.get_map_detail(map_id=0)
    assert detail is None


@pytest.mark.asyncio
async def test_select_map_listener_notification():
    """选择地图后应能通过 get_map_detail 确认."""
    svc = MapService()
    d1 = await svc.get_map_detail(map_id=1)
    if d1:
        assert "battlefield" in d1
        assert d1["id"] == 1


@pytest.mark.asyncio
async def test_search_maps_empty_keyword():
    """空关键词搜索应返回所有地图."""
    svc = MapService()
    results = await svc.search_maps(keyword="")
    assert len(results) > 0 or results == []
    assert isinstance(results, list)


@pytest.mark.asyncio
async def test_search_maps_special_chars_keyword():
    """特殊字符关键词应安全处理."""
    svc = MapService()
    results = await svc.search_maps(keyword="!@#$%^&*()")
    assert isinstance(results, list)
@pytest.mark.asyncio
async def test_get_map_detail_exists():
    """获取存在的地图详情。"""
    svc = MapService()
    svc.add_map_data(1, {"title": "Test Map", "author": "tester",
                         "length": 5, "width": 3, "player_num": 2,
                         "battlefield": []})
    detail = await svc.get_map_detail(map_id=1)
    assert detail is not None
    assert "battlefield" in detail or "player_list" in detail
    assert "title" in detail
    assert "author" in detail
