"""
用户模式定义
"""
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    """用户基础模式"""
    username: str
    email: str

class UserCreate(UserBase):
    """用户创建模式"""
    password: str
    nickname: Optional[str] = "游戏玩家"

class UserLogin(BaseModel):
    """用户登录模式"""
    username: str
    password: str

class UserUpdate(BaseModel):
    """用户更新模式"""
    nickname: Optional[str] = None
    avatar: Optional[str] = None
    email: Optional[str] = None

class UserAdminUpdate(BaseModel):
    """管理员更新用户模式"""
    nickname: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None

class UserResponse(UserBase):
    """用户响应模式"""
    id: int
    nickname: str
    avatar: str
    role: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    """令牌模式"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
