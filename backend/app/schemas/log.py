"""
操作日志模式定义
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class LogCreate(BaseModel):
    """日志创建模式"""
    user_id: Optional[int] = None
    username: str = "系统"
    action: str
    module: str = "system"
    description: str = ""
    ip_address: str = ""
    user_agent: str = ""

class LogResponse(BaseModel):
    """日志响应模式"""
    id: int
    user_id: Optional[int]
    username: str
    action: str
    module: str
    description: str
    ip_address: str
    created_at: datetime
    
    class Config:
        from_attributes = True
