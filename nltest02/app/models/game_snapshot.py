from sqlalchemy import Column, Integer, String, DateTime, func
from sqlalchemy.dialects.postgresql import JSONB
from app.models.user import Base


class GameSnapshot(Base):
    __tablename__ = "game_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(String(64), nullable=False)
    round = Column(Integer, nullable=False)
    current_seat = Column(Integer, nullable=False)
    game_state = Column(JSONB, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
from dataclasses import dataclass
from typing import Any, Optional
from app.models.user import Base


@dataclass
class GameSnapshot:
    __tablename__ = "game_snapshots"

    id: int = 0
    room_id: str = ""
    round: int = 0
    current_seat: int = 0
    game_state: Any = None  # dict/JSON
    created_at: Optional[str] = None
