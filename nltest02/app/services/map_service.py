from typing import Any, Optional


class MapService:
    """Stub — map catalog CRUD, search, file loading."""

    async def load_maps_from_directory(self) -> int:
        raise NotImplementedError

    async def get_map_list(self) -> list:
        raise NotImplementedError

    async def get_map_detail(self, map_id: int) -> Optional[dict]:
        raise NotImplementedError

    async def search_maps(self, keyword: str) -> list:
        raise NotImplementedError

    def load_map_file(self, file_path: str) -> dict:
        raise NotImplementedError
import json
import os
from typing import Optional, Any


class MapService:
    _maps: dict[int, dict] = {}
    _next_id: int = 1

    async def load_maps_from_directory(self) -> int:
        count = 0
        maps_dir = "maps"
        if os.path.isdir(maps_dir):
            for fn in sorted(os.listdir(maps_dir)):
                if fn.endswith(".json"):
                    try:
                        data = self.load_map_file(os.path.join(maps_dir, fn))
                        mid = int(os.path.splitext(fn)[0])
                        self._add_map(mid, data)
                        count += 1
                    except (ValueError, json.JSONDecodeError, KeyError):
                        pass
        return count

    def _add_map(self, mid: int, data: dict):
        self._maps[mid] = data
        if mid >= self._next_id:
            self._next_id = mid + 1

    async def get_map_list(self) -> list:
        result = []
        for mid, data in self._maps.items():
            result.append({
                "id": mid, "title": data.get("title", ""),
                "author": data.get("author", ""),
                "description": data.get("description", ""),
                "player_num": data.get("player_num", 2),
                "rows": data.get("width", 0), "cols": data.get("length", 0),
                "tags": data.get("tags", ""),
                "file_path": f"maps/{mid}.json",
            })
        return result

    async def get_map_detail(self, map_id: int) -> Optional[dict]:
        if map_id <= 0:
            return None
        data = self._maps.get(map_id)
        if data is None:
            return None
        result = dict(data)
        result["id"] = map_id
        result["length"] = data.get("length", 0)
        result["width"] = data.get("width", 0)
        return result

    async def search_maps(self, keyword: str) -> list:
        if not keyword:
            return await self.get_map_list()
        keyword = keyword.lower()
        result = []
        for mid, data in self._maps.items():
            if keyword in data.get("title", "").lower() or \
               keyword in data.get("author", "").lower() or \
               keyword in data.get("description", "").lower():
                result.append({"id": mid, "title": data.get("title", ""),
                               "author": data.get("author", "")})
        return result

    def load_map_file(self, file_path: str) -> dict:
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"Map file not found: {file_path}")
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or "battlefield" not in data:
            raise ValueError("Invalid map format")
        return data

    def add_map_data(self, map_id: int, data: dict):
        self._maps[map_id] = data
        if map_id >= self._next_id:
            self._next_id = map_id + 1

    def clear(self):
        self._maps.clear()
        self._next_id = 1
