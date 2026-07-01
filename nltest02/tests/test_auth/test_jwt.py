import pytest
from app.services.auth_service import AuthService


@pytest.mark.asyncio
async def test_create_token_and_decode():
    """创建的 JWT token 能正确解码出原始数据."""
    svc = AuthService()
    token = svc.create_token(user_id=42)
    payload = await svc.verify_token(token)
    assert payload is not None
    assert payload["user_id"] == 42


@pytest.mark.asyncio
async def test_expired_token_rejected():
    """过期的 JWT token 应被拒绝."""
    svc = AuthService()
    # 创建一个立即过期的 token（exp 设为过去时间）
    import time
    token = svc.create_token(user_id=1, expires_in=-1)
    payload = await svc.verify_token(token)
    assert payload is None


@pytest.mark.asyncio
async def test_invalid_signature_rejected():
    """无效签名的 token 应被拒绝."""
    svc = AuthService()
    result = await svc.verify_token("eyJhbGciOiJIUzI1NiJ9.eyJ1c2VyX2lkIjoxfQ.invalidsignature")
    assert result is None


@pytest.mark.asyncio
async def test_malformed_token_rejected():
    """格式错误（非 JWT 格式）的 token 应被拒绝."""
    svc = AuthService()
    result = await svc.verify_token("not-a-jwt-token")
    assert result is None


@pytest.mark.asyncio
async def test_empty_token_rejected():
    """空 token 应被拒绝."""
    svc = AuthService()
    result = await svc.verify_token("")
    assert result is None


@pytest.mark.asyncio
async def test_token_contains_expected_claims():
    """Token 应包含标准 JWT claims (sub, exp, iat)."""
    svc = AuthService()
    token = svc.create_token(user_id=7)
    payload = await svc.verify_token(token)
    assert payload["sub"] == 7 or payload["user_id"] == 7
    assert "exp" in payload
    assert "iat" in payload


@pytest.mark.asyncio
async def test_token_used_for_authenticated_request():
    """用有效 token 可访问需要认证的资源."""
    svc = AuthService()
    await svc.register(username="tokentest", password="test123")
    login = await svc.login(username="tokentest", password="test123")
    token = login["data"]["token"]
    user = await svc.verify_token(token)
    assert user is not None
    assert user["user_id"] > 0
