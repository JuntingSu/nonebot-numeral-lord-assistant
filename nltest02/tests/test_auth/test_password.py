import pytest
from app.services.auth_service import AuthService


@pytest.mark.asyncio
async def test_password_hash_not_stored_in_plaintext():
    """密码应以 bcrypt 哈希存储，不可逆推原始密码."""
    svc = AuthService()
    raw_password = "mysecret123"
    hashed = svc.hash_password(raw_password)
    assert hashed != raw_password
    assert hashed.startswith("$2b$") or hashed.startswith("$2a$") or hashed.startswith("$2y$")


@pytest.mark.asyncio
async def test_password_verify_correct():
    """正确密码应能通过验证."""
    svc = AuthService()
    hashed = svc.hash_password("correct_password")
    assert svc.verify_password("correct_password", hashed) is True


@pytest.mark.asyncio
async def test_password_verify_incorrect():
    """错误密码应验证失败."""
    svc = AuthService()
    hashed = svc.hash_password("real_password")
    assert svc.verify_password("wrong_password", hashed) is False


@pytest.mark.asyncio
async def test_password_hash_is_deterministic_check():
    """同一密码每次产生的哈希应不同（bcrypt 自带 salt）. """
    svc = AuthService()
    h1 = svc.hash_password("samepassword")
    h2 = svc.hash_password("samepassword")
    assert h1 != h2
    # 但两个哈希都能验证通过
    assert svc.verify_password("samepassword", h1) is True
    assert svc.verify_password("samepassword", h2) is True


@pytest.mark.asyncio
async def test_empty_password_handling():
    """空密码应被正确处理（不崩溃）. """
    svc = AuthService()
    hashed = svc.hash_password("")
    assert svc.verify_password("", hashed) is True
    assert svc.verify_password("a", hashed) is False


@pytest.mark.asyncio
async def test_password_verify_rejects_none():
    """None 参数应被妥善处理."""
    svc = AuthService()
    with pytest.raises((TypeError, ValueError)):
        svc.verify_password(None, "somehash")
    with pytest.raises((TypeError, ValueError)):
        svc.verify_password("pass", None)


@pytest.mark.asyncio
async def test_password_integration_register_login():
    """密码哈希应在注册-登录流程中正确工作."""
    svc = AuthService()
    await svc.register(username="passint", password="integrate123")
    # 密码正确能登录
    r1 = await svc.login(username="passint", password="integrate123")
    assert r1["success"] is True
    # 密码错误不能登录
    r2 = await svc.login(username="passint", password="wrongpass")
    assert r2["success"] is False
    # 数据库存储的是哈希，不是明文
    user = await svc.get_user_by_id(r1["data"]["user"]["id"])
    assert user["password_hash"] != "integrate123"
    assert svc.verify_password("integrate123", user["password_hash"]) is True
