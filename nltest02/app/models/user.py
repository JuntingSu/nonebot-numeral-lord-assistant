from sqlalchemy import Column, Integer, String, DateTime, func
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(64), unique=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    matches = Column(Integer, default=0)
    wins = Column(Integer, default=0)
    default_flag = Column(Integer, default=1001)
    created_at = Column(DateTime, server_default=func.now())
from dataclasses import dataclass, field
from typing import Optional


class Base:
    """Stub base class."""
    pass


@dataclass
class User:
    __tablename__ = "users"

    id: int = 0
    username: str = ""
    password_hash: str = ""
    matches: int = 0
    wins: int = 0
    default_flag: int = 1001
    created_at: Optional[str] = None
