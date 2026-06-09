"""
评价模式定义
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ReviewCreate(BaseModel):
    """评价创建模式"""
    game_id: int
    rating: float = Field(ge=1, le=5, description="评分，1-5分")
    content: Optional[str] = ""

class ReviewUpdate(BaseModel):
    """评价更新模式"""
    rating: Optional[float] = Field(None, ge=1, le=5, description="评分，1-5分")
    content: Optional[str] = None

class ReviewResponse(BaseModel):
    """评价响应模式"""
    id: int
    game_id: int
    user_id: int
    rating: float
    content: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ReviewWithUserResponse(BaseModel):
    """带用户信息的评价响应模式"""
    id: int
    game_id: int
    user_id: int
    rating: float
    content: str
    created_at: datetime
    updated_at: datetime
    user_nickname: str
    user_avatar: str
