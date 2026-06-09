"""
游戏模式定义
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class GameBase(BaseModel):
    """游戏基础模式"""
    name: str
    description: Optional[str] = ""
    cover_image: Optional[str] = "/assets/game-cover.jpg"
    price: int
    original_price: Optional[int] = 0
    discount: Optional[float] = 1.0
    category: Optional[str] = "动作"
    developer: Optional[str] = "未知开发商"
    publisher: Optional[str] = "未知发行商"
    release_date: Optional[str] = "2024-01-01"

class GameCreate(GameBase):
    """游戏创建模式"""
    stock: Optional[int] = 999
    is_featured: Optional[bool] = False

class GameUpdate(BaseModel):
    """游戏更新模式"""
    name: Optional[str] = None
    description: Optional[str] = None
    cover_image: Optional[str] = None
    price: Optional[int] = None
    original_price: Optional[int] = None
    discount: Optional[float] = None
    category: Optional[str] = None
    developer: Optional[str] = None
    publisher: Optional[str] = None
    release_date: Optional[str] = None
    stock: Optional[int] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None

class GameResponse(GameBase):
    """游戏响应模式"""
    id: int
    rating: float
    sales: int
    stock: int
    is_featured: bool
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
