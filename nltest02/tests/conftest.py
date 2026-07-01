import asyncio
from typing import AsyncGenerator
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio


# =========== Event Loop ===========

@pytest.fixture(scope="session")
def event_loop():
    """Session-scoped event loop for pytest-asyncio."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# =========== Sample Map Data ===========

@pytest.fixture
def sample_map_data() -> dict:
    """A minimal 3x5 map for testing."""
    return {
        "version": 1,
        "title": "Test Map",
        "description": "A test map for unit tests.",
        "author": "tester",
        "length": 5,
        "width": 3,
        "random_spawn": False,
        "cycling": False,
        "fog_mode": False,
        "star_mode": {"is_open": False, "three_star_turn": 0, "two_star_turn": 0},
        "player_num": 2,
        "player_list": [
            {"seat": 1, "team": 1, "name": "Red", "computer": 255, "flag": 1001},
            {"seat": 2, "team": 2, "name": "Blue", "computer": 255, "flag": 1002},
        ],
        "battlefield": [
            # row 0 (bottom): cols 0..4
            ["stronghold", {"owner": 1, "strength": 3}],
            ["plain",     {"owner": 0, "strength": 0}],
            ["plain",     {"owner": 0, "strength": 0}],
            ["plain",     {"owner": 0, "strength": 0}],
            ["stronghold", {"owner": 2, "strength": 3}],
            # row 1: cols 0..4
            ["plain",     {"owner": 0, "strength": 0}],
            ["plain",     {"owner": 1, "strength": 1}],
            ["mountain",  {"owner": 0, "strength": 0}],
            ["plain",     {"owner": 2, "strength": 1}],
            ["plain",     {"owner": 0, "strength": 0}],
            # row 2 (top): cols 0..4
            ["plain",     {"owner": 0, "strength": 0}],
            ["ocean",     {"owner": 0, "strength": 0}],
            ["void",      {"owner": 0, "strength": 0}],
            ["plain",     {"owner": 0, "strength": 0}],
            ["plain",     {"owner": 0, "strength": 0}],
        ],
    }


# =========== WebSocket Stub ===========

class WebSocketStub:
    """A fake WebSocket that records sent messages."""

    def __init__(self):
        self.sent_messages: list[dict] = []
        self.closed = False

    async def send_json(self, data: dict) -> None:
        self.sent_messages.append(data)

    async def receive_json(self) -> dict:
        raise NotImplementedError("Use send_to_ws or similar instead")

    async def close(self, code: int = 1000) -> None:
        self.closed = True


@pytest.fixture
def ws_stub() -> WebSocketStub:
    """A WebSocket stub that captures sent_messages."""
    return WebSocketStub()


# =========== Auth Context Helper ===========

@pytest.fixture
def test_credentials() -> dict:
    return {"username": "testuser", "password": "testpass123"}


@pytest.fixture
def test_credentials_2() -> dict:
    return {"username": "testuser2", "password": "testpass456"}


# =========== Room / Settings Factories ===========

@pytest.fixture
def room_create_data() -> dict:
    return {
        "name": "Test Room",
        "password": "",
        "allow_spectate": True,
        "fog_mode": False,
        "random_spawn": False,
        "map_id": 1,
        "time_settings": {"step_time": 30, "game_time": 600, "additional_time": 5},
    }


@pytest.fixture
def time_settings_data() -> dict:
    return {"step_time": 30, "game_time": 600, "additional_time": 5}


# =========== Map List / Detail fixture data ===========

@pytest.fixture
def map_list_response() -> list[dict]:
    return [
        {"id": 1, "title": "Test Map", "author": "tester",
         "description": "A test map", "player_num": 2, "rows": 3, "cols": 5,
         "tags": "test,2p", "file_path": "maps/1.json"},
    ]


@pytest.fixture
def map_detail_response() -> dict:
    return {
        "id": 1, "title": "Test Map", "author": "tester",
        "description": "A test map",
        "length": 5, "width": 3, "player_num": 2,
        "player_list": [{"seat": 1, "team": 1, "name": "Red", "computer": 255, "flag": 1001}],
        "battlefield": [["plain", {"owner": 0, "strength": 0}]],
    }
