"""
评价模式定义
"""
from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime

class ReviewCreate(BaseModel):
    """评价创建模式"""
    game_id: int
    rating: int
    content: Optional[str] = ""

    @field_validator("rating")
    @classmethod
    def validate_rating(cls, v):
        if v < 1 or v > 5:
            raise ValueError("评分必须在1-5之间")
        return v

class ReviewResponse(BaseModel):
    """评价响应模式"""
    id: int
    user_id: int
    game_id: int
    rating: int
    content: str
    created_at: datetime
    updated_at: Optional[datetime]
    username: Optional[str] = None
    nickname: Optional[str] = None

    class Config:
        from_attributes = True

class ReviewSummary(BaseModel):
    """评价汇总模式"""
    average_rating: float
    total_count: int
