"""
认证功能自动化测试
"""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

# 标记为异步测试
pytestmark = pytest.mark.asyncio

async def test_root():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "游戏商城API服务正在运行"

async def test_login():
    """测试注册 + 登录流程"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        test_username = "test_auto_login_user"

        # 1. 尝试注册
        await ac.post("/api/auth/register", json={
            "username": test_username,
            "password": "password123",
            "email": f"{test_username}@example.com",
            "nickname": "AutoTest"
        })

        # 2. 登录
        response = await ac.post("/api/auth/login", json={
            "username": test_username,
            "password": "password123"
        })

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
