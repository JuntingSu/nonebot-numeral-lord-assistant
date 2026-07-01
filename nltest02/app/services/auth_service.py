from dataclasses import dataclass
from typing import Optional


class AuthService:
    """Stub — registration, login, JWT token management."""

    async def register(self, username: str, password: str) -> dict:
        raise NotImplementedError

    async def login(self, username: str, password: str) -> Optional[dict]:
        raise NotImplementedError

    async def verify_token(self, token: str) -> Optional[dict]:
        raise NotImplementedError

    def create_token(self, user_id: int) -> str:
        raise NotImplementedError

    def hash_password(self, password: str) -> str:
        raise NotImplementedError

    def verify_password(self, password: str, hashed: str) -> bool:
        raise NotImplementedError

    async def get_user_by_id(self, user_id: int) -> Optional[dict]:
        raise NotImplementedError
import time
from typing import Optional

import bcrypt
import jwt

from app.config import settings


class AuthService:
    """用户注册、登录、JWT token 管理。"""

    _users_db: dict[int, dict] = {}
    _next_id: int = 1

    async def register(self, username: str, password: str) -> dict:
        if not username or not username.strip():
            return {"success": False, "data": {"message": "用户名不能为空"}}
        if not password or len(password) < 3:
            return {"success": False, "data": {"message": "密码长度不能少于3位"}}
        if any(c in username for c in "@#$%^&*()=+\\/|"):
            return {"success": False, "data": {"message": "用户名包含非法字符"}}
        username = username.strip()
        for u in self._users_db.values():
            if u["username"] == username:
                return {"success": False, "data": {"message": "用户名已存在"}}
        uid = self._next_id
        self._next_id += 1
        password_hash = self.hash_password(password)
        self._users_db[uid] = {
            "id": uid,
            "username": username,
            "password_hash": password_hash,
            "matches": 0,
            "wins": 0,
            "default_flag": 1001,
        }
        return {"success": True, "data": {"message": "注册成功"}}

    async def login(self, username: str, password: str) -> Optional[dict]:
        if not username or not password:
            return {"success": False, "data": {"message": "用户名或密码不能为空"}}
        username = username.strip()
        target = None
        for u in self._users_db.values():
            if u["username"] == username:
                target = u
                break
        if target is None:
            return {"success": False, "data": {"message": "用户不存在"}}
        if not self.verify_password(password, target["password_hash"]):
            return {"success": False, "data": {"message": "密码错误"}}
        token = self.create_token(target["id"])
        return {
            "success": True,
            "data": {
                "token": token,
                "user": {
                    "id": target["id"],
                    "username": target["username"],
                    "matches": target["matches"],
                    "wins": target["wins"],
                    "default_flag": target["default_flag"],
                },
            },
        }

    def create_token(self, user_id: int, expires_in: Optional[int] = None) -> str:
        if expires_in is None:
            expires_in = settings.JWT_EXPIRE_HOURS * 3600
        payload = {
            "user_id": user_id,
            "sub": user_id,
            "iat": int(time.time()),
            "exp": int(time.time()) + expires_in,
        }
        return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

    async def verify_token(self, token: str) -> Optional[dict]:
        if not token:
            return None
        try:
            payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None

    def hash_password(self, password: str) -> str:
        if password is None:
            raise ValueError("password cannot be None")
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

    def verify_password(self, password: str, hashed: str) -> bool:
        if password is None or hashed is None:
            raise ValueError("password and hashed cannot be None")
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))

    async def get_user_by_id(self, user_id: int) -> Optional[dict]:
        return self._users_db.get(user_id)
import time
from typing import Optional

import bcrypt
import jwt

from app.config import settings


class AuthService:
    """用户注册、登录、JWT token 管理。"""

    _users_db: dict[int, dict] = {}
    _next_id: int = 1

    async def register(self, username: str, password: str) -> dict:
        if not username or not username.strip():
            return {"success": False, "data": {"message": "用户名不能为空"}}
        if not password or len(password) < 6:
            return {"success": False, "data": {"message": "密码长度不能少于6位"}}
        if any(c in username for c in "@#$%^&*()=+\\/|"):
            return {"success": False, "data": {"message": "用户名包含非法字符"}}
        username = username.strip()
        for u in self._users_db.values():
            if u["username"] == username:
                return {"success": False, "data": {"message": "用户名已存在"}}
        uid = self._next_id
        self._next_id += 1
        password_hash = self.hash_password(password)
        self._users_db[uid] = {
            "id": uid,
            "username": username,
            "password_hash": password_hash,
            "matches": 0,
            "wins": 0,
            "default_flag": 1001,
        }
        return {"success": True, "data": {"message": "注册成功"}}

    async def login(self, username: str, password: str) -> Optional[dict]:
        if not username or not password:
            return {"success": False, "data": {"message": "用户名或密码不能为空"}}
        username = username.strip()
        target = None
        for u in self._users_db.values():
            if u["username"] == username:
                target = u
                break
        if target is None:
            return {"success": False, "data": {"message": "用户不存在"}}
        if not self.verify_password(password, target["password_hash"]):
            return {"success": False, "data": {"message": "密码错误"}}
        token = self.create_token(target["id"])
        return {
            "success": True,
            "data": {
                "token": token,
                "user": {
                    "id": target["id"],
                    "username": target["username"],
                    "matches": target["matches"],
                    "wins": target["wins"],
                    "default_flag": target["default_flag"],
                },
            },
        }

    def create_token(self, user_id: int, expires_in: Optional[int] = None) -> str:
        if expires_in is None:
            expires_in = settings.JWT_EXPIRE_HOURS * 3600
        payload = {
            "user_id": user_id,
            "sub": str(user_id),
            "iat": int(time.time()),
            "exp": int(time.time()) + expires_in,
        }
        return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

    async def verify_token(self, token: str) -> Optional[dict]:
        if not token:
            return None
        try:
            payload = jwt.decode(
                token, settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM],
                options={"verify_exp": True},
            )
            return payload
        except Exception:
            return None

    def hash_password(self, password: str) -> str:
        if password is None:
            raise ValueError("password cannot be None")
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

    def verify_password(self, password: str, hashed: str) -> bool:
        if password is None or hashed is None:
            raise ValueError("password and hashed cannot be None")
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))

    async def get_user_by_id(self, user_id: int) -> Optional[dict]:
        return self._users_db.get(user_id)

    async def get_user_by_username(self, username: str) -> Optional[dict]:
        for u in self._users_db.values():
            if u["username"] == username:
                return u
        return None
