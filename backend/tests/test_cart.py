"""
购物车核心业务自动化集成测试
"""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

pytestmark = pytest.mark.asyncio


async def _register_and_login(client: AsyncClient, username: str = "cart_test_user"):
    """辅助函数：注册并登录用户，返回 token"""
    # 注册
    await client.post("/api/auth/register", json={
        "username": username,
        "password": "testpass123",
        "email": f"{username}@test.com",
        "nickname": "购物车测试用户"
    })
    # 登录
    res = await client.post("/api/auth/login", json={
        "username": username,
        "password": "testpass123"
    })
    data = res.json()
    return data["access_token"]


async def _get_first_game_id(client: AsyncClient):
    """辅助函数：获取第一个可用游戏的 ID"""
    res = await client.get("/api/games", params={"page": 1, "page_size": 1})
    data = res.json()
    items = data.get("data", [])
    if items:
        return items[0]["id"]
    return None


class TestCart:
    """购物车功能集成测试"""

    async def test_add_item_to_cart(self):
        """测试添加商品到购物车"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            token = await _register_and_login(ac, "cart_add_user")
            game_id = await _get_first_game_id(ac)
            assert game_id is not None, "数据库中没有可用游戏，请先运行 init_db.py"

            # 添加到购物车
            res = await ac.post("/api/cart", json={
                "game_id": game_id,
                "quantity": 2
            }, headers={"Authorization": f"Bearer {token}"})

            assert res.status_code == 200
            data = res.json()
            assert data["code"] == 200
            assert data["message"] == "添加成功"

    async def test_get_cart(self):
        """测试获取购物车列表"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            token = await _register_and_login(ac, "cart_get_user")
            game_id = await _get_first_game_id(ac)

            # 先添加
            await ac.post("/api/cart", json={
                "game_id": game_id,
                "quantity": 1
            }, headers={"Authorization": f"Bearer {token}"})

            # 获取购物车
            res = await ac.get("/api/cart",
                               headers={"Authorization": f"Bearer {token}"})
            assert res.status_code == 200
            data = res.json()
            assert data["code"] == 200
            assert isinstance(data["data"], list)
            assert len(data["data"]) >= 1

    async def test_update_cart_item(self):
        """测试更新购物车数量"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            token = await _register_and_login(ac, "cart_update_user")
            game_id = await _get_first_game_id(ac)

            # 添加
            await ac.post("/api/cart", json={
                "game_id": game_id,
                "quantity": 1
            }, headers={"Authorization": f"Bearer {token}"})

            # 获取购物车找到刚添加的 item id
            res = await ac.get("/api/cart",
                               headers={"Authorization": f"Bearer {token}"})
            cart_items = res.json()["data"]
            item_id = cart_items[0]["id"]

            # 更新数量
            res = await ac.put(f"/api/cart/{item_id}", json={
                "quantity": 5
            }, headers={"Authorization": f"Bearer {token}"})
            assert res.status_code == 200
            assert res.json()["message"] == "更新成功"

    async def test_remove_cart_item(self):
        """测试删除购物车项"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            token = await _register_and_login(ac, "cart_remove_user")
            game_id = await _get_first_game_id(ac)

            # 添加
            await ac.post("/api/cart", json={
                "game_id": game_id,
                "quantity": 1
            }, headers={"Authorization": f"Bearer {token}"})

            # 获取 item id
            res = await ac.get("/api/cart",
                               headers={"Authorization": f"Bearer {token}"})
            item_id = res.json()["data"][0]["id"]

            # 删除
            res = await ac.delete(f"/api/cart/{item_id}",
                                  headers={"Authorization": f"Bearer {token}"})
            assert res.status_code == 200
            assert res.json()["message"] == "删除成功"

    async def test_clear_cart(self):
        """测试清空购物车"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            token = await _register_and_login(ac, "cart_clear_user")
            game_id = await _get_first_game_id(ac)

            # 添加
            await ac.post("/api/cart", json={
                "game_id": game_id,
                "quantity": 1
            }, headers={"Authorization": f"Bearer {token}"})

            # 清空
            res = await ac.delete("/api/cart",
                                  headers={"Authorization": f"Bearer {token}"})
            assert res.status_code == 200
            assert res.json()["message"] == "购物车已清空"

            # 验证清空后为空
            res = await ac.get("/api/cart",
                               headers={"Authorization": f"Bearer {token}"})
            assert len(res.json()["data"]) == 0
