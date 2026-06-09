"""
管理员路由
"""
import os
import uuid
from fastapi import APIRouter, Depends, Query, Request, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, timedelta
from ..core.database import get_db
from ..core.security import get_current_admin
from ..models.user import User
from ..models.game import Game
from ..models.order import Order
from ..schemas.user import UserResponse, UserAdminUpdate
from ..schemas.game import GameCreate, GameUpdate, GameResponse
from ..schemas.order import OrderUpdate, OrderResponse
from ..schemas.log import LogResponse
from ..schemas.common import PageResponse, DataResponse, StatsResponse
from ..services.user_service import user_service
from ..services.game_service import game_service
from ..services.order_service import order_service
from ..services.log_service import log_service

router = APIRouter(prefix="/admin", tags=["管理后台"])

# 允许的图片类型
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}

# 上传目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "images")
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ==================== 图片上传 ====================

@router.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    admin=Depends(get_current_admin)
):
    """上传图片文件"""
    # 验证文件类型
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="不支持的图片格式，仅支持 JPG/PNG/GIF/WEBP")

    # 获取文件扩展名
    _, ext = os.path.splitext(file.filename or "image.jpg")
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="不支持的文件扩展名")

    # 生成唯一文件名
    filename = f"{uuid.uuid4().hex}{ext.lower()}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    # 保存文件
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:  # 5MB 限制
        raise HTTPException(status_code=400, detail="文件大小不能超过 5MB")

    with open(filepath, "wb") as f:
        f.write(content)

    # 返回图片 URL
    image_url = f"/static/images/{filename}"
    return {"code": 200, "message": "上传成功", "data": {"url": image_url}}

# ==================== 统计数据 ====================

@router.get("/stats", response_model=DataResponse)
async def get_stats(
    admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """获取统计数据"""
    today = datetime.utcnow().date()
    
    total_users = db.query(User).count()
    total_games = db.query(Game).count()
    total_orders = db.query(Order).filter(Order.status != "cancelled").count()
    total_revenue = db.query(func.sum(Order.total_amount)).filter(
        Order.status.in_(["paid", "shipped", "completed"])
    ).scalar() or 0
    
    today_orders = db.query(Order).filter(
        func.date(Order.created_at) == today,
        Order.status != "cancelled"
    ).count()
    today_revenue = db.query(func.sum(Order.total_amount)).filter(
        func.date(Order.created_at) == today,
        Order.status.in_(["paid", "shipped", "completed"])
    ).scalar() or 0
    
    return DataResponse(data=StatsResponse(
        total_users=total_users,
        total_games=total_games,
        total_orders=total_orders,
        total_revenue=total_revenue,
        today_orders=today_orders,
        today_revenue=today_revenue
    ))

# ==================== 用户管理 ====================

@router.get("/users", response_model=PageResponse)
async def get_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    keyword: Optional[str] = None,
    admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """获取用户列表"""
    users, total = user_service.get_all(db, page, page_size, keyword)
    return PageResponse(
        data=[UserResponse.model_validate(u) for u in users],
        total=total,
        page=page,
        page_size=page_size
    )

@router.put("/users/{user_id}", response_model=DataResponse)
async def update_user(
    user_id: int,
    user_data: UserAdminUpdate,
    request: Request,
    admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """更新用户"""
    user = user_service.admin_update(db, user_id, user_data)
    
    log_service.log_action(
        db, admin.id, admin.username, "更新用户", "用户管理",
        f"更新用户 {user.username} 的信息",
        request.client.host if request.client else ""
    )
    
    return DataResponse(message="更新成功", data=UserResponse.model_validate(user))

@router.delete("/users/{user_id}", response_model=DataResponse)
async def delete_user(
    user_id: int,
    request: Request,
    admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """删除用户"""
    user = user_service.get_by_id(db, user_id)
    username = user.username
    user_service.delete(db, user_id)
    
    log_service.log_action(
        db, admin.id, admin.username, "删除用户", "用户管理",
        f"删除用户 {username}",
        request.client.host if request.client else ""
    )
    
    return DataResponse(message="删除成功")

# ==================== 游戏管理 ====================

@router.get("/games", response_model=PageResponse)
async def get_games(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    keyword: Optional[str] = None,
    category: Optional[str] = None,
    admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """获取游戏列表（包含下架）"""
    games, total = game_service.get_all(
        db, page, page_size, keyword, category, active_only=False
    )
    return PageResponse(
        data=[GameResponse.model_validate(g) for g in games],
        total=total,
        page=page,
        page_size=page_size
    )

@router.post("/games", response_model=DataResponse)
async def create_game(
    game_data: GameCreate,
    request: Request,
    admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """创建游戏"""
    game = game_service.create(db, game_data)
    
    log_service.log_action(
        db, admin.id, admin.username, "创建游戏", "游戏管理",
        f"创建游戏 {game.name}",
        request.client.host if request.client else ""
    )
    
    return DataResponse(message="创建成功", data=GameResponse.model_validate(game))

@router.put("/games/{game_id}", response_model=DataResponse)
async def update_game(
    game_id: int,
    game_data: GameUpdate,
    request: Request,
    admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """更新游戏"""
    game = game_service.update(db, game_id, game_data)
    
    log_service.log_action(
        db, admin.id, admin.username, "更新游戏", "游戏管理",
        f"更新游戏 {game.name}",
        request.client.host if request.client else ""
    )
    
    return DataResponse(message="更新成功", data=GameResponse.model_validate(game))

@router.delete("/games/{game_id}", response_model=DataResponse)
async def delete_game(
    game_id: int,
    request: Request,
    admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """删除游戏"""
    game = game_service.get_by_id(db, game_id)
    game_name = game.name
    game_service.delete(db, game_id)
    
    log_service.log_action(
        db, admin.id, admin.username, "删除游戏", "游戏管理",
        f"删除游戏 {game_name}",
        request.client.host if request.client else ""
    )
    
    return DataResponse(message="删除成功")

# ==================== 订单管理 ====================

@router.get("/orders", response_model=PageResponse)
async def get_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    status: Optional[str] = None,
    keyword: Optional[str] = None,
    admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """获取订单列表"""
    orders, total = order_service.get_all(db, page, page_size, status, keyword)
    return PageResponse(
        data=[OrderResponse.model_validate(o) for o in orders],
        total=total,
        page=page,
        page_size=page_size
    )

@router.put("/orders/{order_id}", response_model=DataResponse)
async def update_order(
    order_id: int,
    order_data: OrderUpdate,
    request: Request,
    admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """更新订单状态"""
    order = order_service.get_by_id(db, order_id)
    if order_data.status:
        order = order_service.update_status(db, order_id, order_data.status)
    
    log_service.log_action(
        db, admin.id, admin.username, "更新订单", "订单管理",
        f"更新订单 {order.order_no} 状态为 {order.status}",
        request.client.host if request.client else ""
    )
    
    return DataResponse(message="更新成功", data=OrderResponse.model_validate(order))

@router.post("/orders/{order_id}/cancel", response_model=DataResponse)
async def cancel_order(
    order_id: int,
    request: Request,
    admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """取消订单"""
    order = order_service.cancel(db, order_id)
    
    log_service.log_action(
        db, admin.id, admin.username, "取消订单", "订单管理",
        f"取消订单 {order.order_no}",
        request.client.host if request.client else ""
    )
    
    return DataResponse(message="订单已取消", data=OrderResponse.model_validate(order))

# ==================== 操作日志 ====================

@router.get("/logs", response_model=PageResponse)
async def get_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    module: Optional[str] = None,
    admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """获取操作日志"""
    logs, total = log_service.get_all(db, page, page_size, module)
    return PageResponse(
        data=[LogResponse.model_validate(l) for l in logs],
        total=total,
        page=page,
        page_size=page_size
    )
