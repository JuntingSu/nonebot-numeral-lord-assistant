import pytest
from app.services.auth_service import AuthService


@pytest.mark.asyncio
async def test_register_user_success():
    """注册新用户返回成功消息并写入数据库."""
    svc = AuthService()
    result = await svc.register(username="newuser", password="secure123")
    assert result["success"] is True
    assert "message" in result["data"]
    assert result["data"]["message"] == "注册成功"


@pytest.mark.asyncio
async def test_register_duplicate_username():
    """重复用户名注册应返回失败."""
    svc = AuthService()
    await svc.register(username="dupuser", password="secure123")
    result = await svc.register(username="dupuser", password="other456")
    assert result["success"] is False
    assert "用户名已存在" in result["data"]["message"]


@pytest.mark.asyncio
async def test_register_empty_username():
    """用户名为空时应返回校验错误."""
    svc = AuthService()
    result = await svc.register(username="", password="secure123")
    assert result["success"] is False


@pytest.mark.asyncio
async def test_register_password_too_short():
    """密码长度不足（<6位）时应返回失败."""
    svc = AuthService()
    result = await svc.register(username="newuser", password="12")
    assert result["success"] is False
    assert "password" in result["data"]["message"].lower()


@pytest.mark.asyncio
async def test_register_username_with_special_chars():
    """用户名含特殊字符时应返回失败."""
    svc = AuthService()
    result = await svc.register(username="user@#$%", password="secure123")
    assert result["success"] is False


@pytest.mark.asyncio
async def test_register_after_login_flow():
    """注册后应能正常登录."""
    svc = AuthService()
    reg = await svc.register(username="flowuser", password="flowpass123")
    assert reg["success"] is True
    login = await svc.login(username="flowuser", password="flowpass123")
    assert login["success"] is True
    assert "token" in login["data"]
import pytest
from app.services.auth_service import AuthService


@pytest.mark.asyncio
async def test_register_user_success():
    """注册新用户返回成功消息并写入数据库."""
    svc = AuthService()
    result = await svc.register(username="newuser", password="secure123")
    assert result["success"] is True
    assert "message" in result["data"]
    assert result["data"]["message"] == "注册成功"


@pytest.mark.asyncio
async def test_register_duplicate_username():
    """重复用户名注册应返回失败."""
    svc = AuthService()
    await svc.register(username="dupuser", password="secure123")
    result = await svc.register(username="dupuser", password="other456")
    assert result["success"] is False
    assert "已存在" in result["data"]["message"]


@pytest.mark.asyncio
async def test_register_empty_username():
    """用户名为空时应返回校验错误."""
    svc = AuthService()
    result = await svc.register(username="", password="secure123")
    assert result["success"] is False


@pytest.mark.asyncio
async def test_register_password_too_short():
    """密码长度不足（<6位）时应返回失败."""
    svc = AuthService()
    result = await svc.register(username="newuser", password="12")
    assert result["success"] is False
    assert any(kw in result["data"]["message"] for kw in ["密码", "password", "长度"])


@pytest.mark.asyncio
async def test_register_username_with_special_chars():
    """用户名含特殊字符时应返回失败."""
    svc = AuthService()
    result = await svc.register(username="user@#$%", password="secure123")
    assert result["success"] is False


@pytest.mark.asyncio
async def test_register_after_login_flow():
    """注册后应能正常登录."""
    svc = AuthService()
    reg = await svc.register(username="flowuser", password="flowpass123")
    assert reg["success"] is True
    login = await svc.login(username="flowuser", password="flowpass123")
    assert login["success"] is True
    assert "token" in login["data"]
