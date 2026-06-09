"""
订单模式定义
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class OrderItemBase(BaseModel):
    """订单项基础模式"""
    game_id: int
    quantity: int = 1

class OrderItemResponse(BaseModel):
    """订单项响应模式"""
    id: int
    game_id: int
    game_name: str
    game_cover: str
    price: int
    quantity: int
    
    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    """订单创建模式"""
    items: List[OrderItemBase]
    payment_method: Optional[str] = "alipay"
    remark: Optional[str] = ""

class OrderFromCart(BaseModel):
    """从购物车创建订单"""
    cart_item_ids: List[int]
    payment_method: Optional[str] = "alipay"
    remark: Optional[str] = ""

class OrderUpdate(BaseModel):
    """订单更新模式（管理员）"""
    status: Optional[str] = None
    remark: Optional[str] = None

class PaymentRequest(BaseModel):
    """支付请求"""
    payment_method: str = "alipay"

class OrderResponse(BaseModel):
    """订单响应模式"""
    id: int
    order_no: str
    user_id: int
    total_amount: int
    status: str
    payment_method: str
    remark: str
    created_at: datetime
    paid_at: Optional[datetime]
    items: List[OrderItemResponse]
    
    class Config:
        from_attributes = True
