import pytest
from app.services.auth_service import AuthService


@pytest.mark.asyncio
async def test_login_success():
    """正确用户名密码登录，返回 token 和用户信息."""
    svc = AuthService()
    await svc.register(username="loginuser", password="loginpass123")
    result = await svc.login(username="loginuser", password="loginpass123")
    assert result["success"] is True
    assert "token" in result["data"]
    assert result["data"]["user"]["username"] == "loginuser"
    assert result["data"]["user"]["id"] > 0


@pytest.mark.asyncio
async def test_login_wrong_password():
    """密码错误应返回失败."""
    svc = AuthService()
    await svc.register(username="wrongpass", password="correct123")
    result = await svc.login(username="wrongpass", password="wrong456")
    assert result["success"] is False


@pytest.mark.asyncio
async def test_login_nonexistent_user():
    """用户不存在应返回失败."""
    svc = AuthService()
    result = await svc.login(username="nobody", password="anypass")
    assert result["success"] is False


@pytest.mark.asyncio
async def test_login_empty_credentials():
    """用户名或密码为空应返回失败."""
    svc = AuthService()
    result = await svc.login(username="", password="")
    assert result["success"] is False


@pytest.mark.asyncio
async def test_login_partial_credentials():
    """仅提供用户名不提供密码应返回失败."""
    svc = AuthService()
    await svc.register(username="partial", password="valid456")
    result = await svc.login(username="partial", password="")
    assert result["success"] is False


@pytest.mark.asyncio
async def test_login_case_sensitive_username():
    """用户名应区分大小写."""
    svc = AuthService()
    await svc.register(username="CaseUser", password="pass123")
    result = await svc.login(username="caseuser", password="pass123")
    assert result["success"] is False


@pytest.mark.asyncio
async def test_login_returns_correct_user_data():
    """登录返回的用户数据应与注册信息一致."""
    svc = AuthService()
    await svc.register(username="datacheck", password="check123")
    result = await svc.login(username="datacheck", password="check123")
    user = result["data"]["user"]
    assert user["username"] == "datacheck"
    assert isinstance(user["id"], int)
    assert isinstance(user["matches"], int)
    assert isinstance(user["wins"], int)
    assert user["default_flag"] == 1001
