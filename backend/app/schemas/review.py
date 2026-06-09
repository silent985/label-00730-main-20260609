"""
评价模式定义
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime

class ReviewCreate(BaseModel):
    """评价创建模式"""
    game_id: int
    rating: int = Field(..., ge=1, le=5, description="评分 1-5 星")
    content: str = Field(..., min_length=1, max_length=500, description="文字描述，必填")

    @field_validator("content")
    @classmethod
    def content_not_blank(cls, v: str) -> str:
        """文字描述不能为空白字符"""
        if v is None or not v.strip():
            raise ValueError("文字描述不能为空")
        return v.strip()

class ReviewResponse(BaseModel):
    """评价响应模式"""
    id: int
    user_id: int
    game_id: int
    rating: int
    content: str
    created_at: datetime
    user_nickname: Optional[str] = ""

    class Config:
        from_attributes = True
