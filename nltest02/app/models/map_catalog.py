from sqlalchemy import Column, Integer, String, Text, DateTime, func
from app.models.user import Base


class MapCatalog(Base):
    __tablename__ = "map_catalog"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(128), nullable=False)
    author = Column(String(64), nullable=False)
    description = Column(Text, default="")
    player_num = Column(Integer, nullable=False)
    rows = Column(Integer, nullable=False)
    cols = Column(Integer, nullable=False)
    tags = Column(String(256), default="")
    file_path = Column(String(256), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
from dataclasses import dataclass, field
from typing import Optional
from app.models.user import Base


@dataclass
class MapCatalog:
    __tablename__ = "map_catalog"

    id: int = 0
    title: str = ""
    author: str = ""
    description: str = ""
    player_num: int = 0
    rows: int = 0
    cols: int = 0
    tags: str = ""
    file_path: str = ""
    created_at: Optional[str] = None
