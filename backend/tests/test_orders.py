"""
订单核心业务自动化集成测试
"""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

pytestmark = pytest.mark.asyncio


async def _register_and_login(client: AsyncClient, username: str):
    """辅助函数：注册并登录用户，返回 token"""
    await client.post("/api/auth/register", json={
        "username": username,
        "password": "testpass123",
        "email": f"{username}@test.com",
        "nickname": "订单测试用户"
    })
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


class TestOrders:
    """订单功能集成测试"""

    async def test_create_order(self):
        """测试直接创建订单"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            token = await _register_and_login(ac, "order_create_user")
            game_id = await _get_first_game_id(ac)
            assert game_id is not None, "数据库中没有可用游戏，请先运行 init_db.py"

            headers = {"Authorization": f"Bearer {token}"}

            # 创建订单
            res = await ac.post("/api/orders", json={
                "items": [{"game_id": game_id, "quantity": 1}],
                "payment_method": "alipay",
                "remark": "自动化测试订单"
            }, headers=headers)

            assert res.status_code == 200
            data = res.json()
            assert data["code"] == 200
            assert data["message"] == "下单成功"
            assert "order_no" in data["data"]
            assert data["data"]["status"] == "pending"

    async def test_create_order_from_cart(self):
        """测试从购物车结算创建订单"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            token = await _register_and_login(ac, "order_cart_user")
            game_id = await _get_first_game_id(ac)
            headers = {"Authorization": f"Bearer {token}"}

            # 先添加到购物车
            await ac.post("/api/cart", json={
                "game_id": game_id,
                "quantity": 1
            }, headers=headers)

            # 获取购物车 item id
            cart_res = await ac.get("/api/cart", headers=headers)
            cart_items = cart_res.json()["data"]
            cart_item_ids = [item["id"] for item in cart_items]

            # 从购物车创建订单
            res = await ac.post("/api/orders/from-cart", json={
                "cart_item_ids": cart_item_ids,
                "payment_method": "wechat",
                "remark": "购物车结算测试"
            }, headers=headers)

            assert res.status_code == 200
            data = res.json()
            assert data["message"] == "下单成功"

            # 验证购物车已清空
            cart_res = await ac.get("/api/cart", headers=headers)
            assert len(cart_res.json()["data"]) == 0

    async def test_get_orders(self):
        """测试获取订单列表"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            token = await _register_and_login(ac, "order_list_user")
            game_id = await _get_first_game_id(ac)
            headers = {"Authorization": f"Bearer {token}"}

            # 先创建一个订单
            await ac.post("/api/orders", json={
                "items": [{"game_id": game_id, "quantity": 1}],
                "payment_method": "alipay"
            }, headers=headers)

            # 获取订单列表
            res = await ac.get("/api/orders", headers=headers)
            assert res.status_code == 200
            data = res.json()
            assert data["code"] == 200
            assert len(data["data"]) >= 1

    async def test_pay_order(self):
        """测试支付订单"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            token = await _register_and_login(ac, "order_pay_user")
            game_id = await _get_first_game_id(ac)
            headers = {"Authorization": f"Bearer {token}"}

            # 创建订单
            create_res = await ac.post("/api/orders", json={
                "items": [{"game_id": game_id, "quantity": 1}],
                "payment_method": "alipay"
            }, headers=headers)
            order_id = create_res.json()["data"]["id"]

            # 支付订单
            res = await ac.post(f"/api/orders/{order_id}/pay", json={
                "payment_method": "wechat"
            }, headers=headers)

            assert res.status_code == 200
            data = res.json()
            assert data["message"] == "支付成功"
            assert data["data"]["status"] == "shipped"  # 支付后自动发货

    async def test_confirm_receive(self):
        """测试确认收货"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            token = await _register_and_login(ac, "order_confirm_user")
            game_id = await _get_first_game_id(ac)
            headers = {"Authorization": f"Bearer {token}"}

            # 创建并支付订单
            create_res = await ac.post("/api/orders", json={
                "items": [{"game_id": game_id, "quantity": 1}],
                "payment_method": "alipay"
            }, headers=headers)
            order_id = create_res.json()["data"]["id"]

            await ac.post(f"/api/orders/{order_id}/pay", json={
                "payment_method": "alipay"
            }, headers=headers)

            # 确认收货
            res = await ac.post(f"/api/orders/{order_id}/confirm",
                                headers=headers)
            assert res.status_code == 200
            data = res.json()
            assert data["message"] == "确认收货成功"
            assert data["data"]["status"] == "completed"

    async def test_cancel_order(self):
        """测试取消订单"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            token = await _register_and_login(ac, "order_cancel_user")
            game_id = await _get_first_game_id(ac)
            headers = {"Authorization": f"Bearer {token}"}

            # 创建订单
            create_res = await ac.post("/api/orders", json={
                "items": [{"game_id": game_id, "quantity": 1}],
                "payment_method": "alipay"
            }, headers=headers)
            order_id = create_res.json()["data"]["id"]

            # 取消订单
            res = await ac.post(f"/api/orders/{order_id}/cancel",
                                headers=headers)
            assert res.status_code == 200
            data = res.json()
            assert data["message"] == "订单已取消"
            assert data["data"]["status"] == "cancelled"

    async def test_cancel_paid_order_not_allowed(self):
        """测试不允许取消已完成的订单"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            token = await _register_and_login(ac, "order_cancel_fail_user")
            game_id = await _get_first_game_id(ac)
            headers = {"Authorization": f"Bearer {token}"}

            # 创建 → 支付 → 确认收货
            create_res = await ac.post("/api/orders", json={
                "items": [{"game_id": game_id, "quantity": 1}],
                "payment_method": "alipay"
            }, headers=headers)
            order_id = create_res.json()["data"]["id"]

            await ac.post(f"/api/orders/{order_id}/pay", json={
                "payment_method": "alipay"
            }, headers=headers)

            await ac.post(f"/api/orders/{order_id}/confirm",
                          headers=headers)

            # 尝试取消已完成订单
            res = await ac.post(f"/api/orders/{order_id}/cancel",
                                headers=headers)
            assert res.status_code == 400
