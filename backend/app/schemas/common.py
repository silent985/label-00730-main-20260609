"""
通用模式定义
"""
from pydantic import BaseModel
from typing import Optional, List, Any, Generic, TypeVar

T = TypeVar('T')

class ResponseBase(BaseModel):
    """基础响应模式"""
    code: int = 200
    message: str = "操作成功"

class DataResponse(ResponseBase):
    """数据响应模式"""
    data: Optional[Any] = None

class PageParams(BaseModel):
    """分页参数"""
    page: int = 1
    page_size: int = 10

class PageResponse(ResponseBase):
    """分页响应模式"""
    data: List[Any] = []
    total: int = 0
    page: int = 1
    page_size: int = 10

class StatsResponse(BaseModel):
    """统计数据响应"""
    total_users: int = 0
    total_games: int = 0
    total_orders: int = 0
    total_revenue: int = 0
    today_orders: int = 0
    today_revenue: int = 0
