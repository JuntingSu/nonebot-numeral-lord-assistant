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
