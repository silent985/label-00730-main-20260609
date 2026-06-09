"""
购物车模式定义
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from .game import GameResponse

class CartItemCreate(BaseModel):
    """购物车项创建模式"""
    game_id: int
    quantity: int = 1

class CartItemUpdate(BaseModel):
    """购物车项更新模式"""
    quantity: int

class CartItemResponse(BaseModel):
    """购物车项响应模式"""
    id: int
    user_id: int
    game_id: int
    quantity: int
    created_at: datetime
    game: Optional[GameResponse] = None
    
    class Config:
        from_attributes = True
