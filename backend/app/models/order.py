"""
订单模型
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base

class Order(Base):
    """订单表"""
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(50), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    total_amount = Column(Integer, nullable=False)  # 总金额（分）
    status = Column(String(20), default="pending")  # pending, paid, shipped, completed, cancelled
    payment_method = Column(String(20), default="alipay")  # alipay, wechat
    remark = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    paid_at = Column(DateTime, nullable=True)
    
    # 关联
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")

class OrderItem(Base):
    """订单项表"""
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)
    game_name = Column(String(100), nullable=False)
    game_cover = Column(String(255), default="")
    price = Column(Integer, nullable=False)  # 购买时价格（分）
    quantity = Column(Integer, default=1)
    
    # 关联
    order = relationship("Order", back_populates="items")
    game = relationship("Game", back_populates="order_items")
