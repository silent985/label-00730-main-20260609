"""
测试配置 - 使用本地 SQLite 测试数据库
"""
import os
import sys
import pytest

# 设置测试环境变量（必须在导入 app 之前）
TEST_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "test_app.db")
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH}"
os.environ["SECRET_KEY"] = "test-secret-key-for-testing-only"

# 确保能导入 app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import engine, Base, SessionLocal
from app.core.security import get_password_hash
from app.models.user import User
from app.models.game import Game


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """创建测试数据库表和初始数据"""
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # 仅在数据库为空时插入测试数据
        if not db.query(Game).first():
            game = Game(
                name="测试游戏",
                description="用于自动化测试的游戏",
                cover_image="/static/images/test.jpg",
                price=9900,
                original_price=9900,
                discount=1.0,
                category="测试",
                developer="TestDev",
                publisher="TestPub",
                release_date="2024-01-01",
                rating=4.5,
                stock=100
            )
            db.add(game)
            db.commit()
    finally:
        db.close()

    yield

    # 测试结束后清理
    Base.metadata.drop_all(bind=engine)
    if os.path.exists(TEST_DB_PATH):
        try:
            os.remove(TEST_DB_PATH)
        except OSError:
            pass


@pytest.fixture(scope="function")
def db():
    """为每个测试函数提供数据库会话"""
    connection = engine.connect()
    transaction = connection.begin()
    session = SessionLocal(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()


import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest_asyncio.fixture(scope="function")
async def client():
    """异步测试客户端"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
