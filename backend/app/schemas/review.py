"""
评价模式定义
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ReviewCreate(BaseModel):
    """评价创建模式"""
    game_id: int
    order_id: int
    rating: int = Field(..., ge=1, le=5)
    content: str = Field(..., min_length=1, max_length=1000)

class ReviewResponse(BaseModel):
    """评价响应模式"""
    id: int
    user_id: int
    game_id: int
    order_id: int
    rating: int
    content: str
    user_nickname: Optional[str] = None
    user_avatar: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
