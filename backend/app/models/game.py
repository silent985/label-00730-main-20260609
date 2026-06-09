"""
游戏模型
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base

class Game(Base):
    """游戏表"""
    __tablename__ = "games"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    description = Column(Text, default="")
    cover_image = Column(String(255), default="/assets/game-cover.jpg")
    price = Column(Integer, nullable=False)  # 价格（分）
    original_price = Column(Integer, default=0)  # 原价（分）
    discount = Column(Float, default=1.0)  # 折扣
    category = Column(String(50), default="动作")  # 分类
    developer = Column(String(100), default="未知开发商")
    publisher = Column(String(100), default="未知发行商")
    release_date = Column(String(20), default="2024-01-01")
    rating = Column(Float, default=4.5)  # 评分
    sales = Column(Integer, default=0)  # 销量
    stock = Column(Integer, default=999)  # 库存
    is_featured = Column(Boolean, default=False)  # 是否推荐
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联
    order_items = relationship("OrderItem", back_populates="game")
    cart_items = relationship("CartItem", back_populates="game")
    reviews = relationship("Review", back_populates="game", cascade="all, delete-orphan")
