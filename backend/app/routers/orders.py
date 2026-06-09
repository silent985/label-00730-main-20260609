"""
订单路由
"""
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from typing import Optional
from ..core.database import get_db
from ..core.security import get_current_user
from ..schemas.order import OrderCreate, OrderFromCart, OrderResponse, PaymentRequest
from ..schemas.common import PageResponse, DataResponse
from ..services.order_service import order_service
from ..services.log_service import log_service

router = APIRouter(prefix="/orders", tags=["订单"])

@router.get("", response_model=PageResponse)
async def get_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    status: Optional[str] = None,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取我的订单"""
    orders, total = order_service.get_user_orders(
        db, current_user.id, page, page_size, status
    )
    return PageResponse(
        data=[OrderResponse.model_validate(o) for o in orders],
        total=total,
        page=page,
        page_size=page_size
    )

@router.post("", response_model=DataResponse)
async def create_order(
    order_data: OrderCreate,
    request: Request,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建订单"""
    order = order_service.create(db, current_user.id, order_data)
    
    # 记录日志
    log_service.log_action(
        db, current_user.id, current_user.username, "下单", "订单",
        f"创建订单 {order.order_no}，金额 {order.total_amount/100} 元",
        request.client.host if request.client else ""
    )
    
    return DataResponse(
        message="下单成功",
        data=OrderResponse.model_validate(order)
    )

@router.post("/from-cart", response_model=DataResponse)
async def create_order_from_cart(
    cart_data: OrderFromCart,
    request: Request,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """从购物车创建订单"""
    order = order_service.create_from_cart(db, current_user.id, cart_data)
    
    # 记录日志
    log_service.log_action(
        db, current_user.id, current_user.username, "下单", "订单",
        f"从购物车创建订单 {order.order_no}，金额 {order.total_amount/100} 元",
        request.client.host if request.client else ""
    )
    
    return DataResponse(
        message="下单成功",
        data=OrderResponse.model_validate(order)
    )

@router.get("/{order_id}", response_model=DataResponse)
async def get_order(
    order_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取订单详情"""
    order = order_service.get_by_id(db, order_id)
    if order.user_id != current_user.id:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="无权查看此订单")
    return DataResponse(data=OrderResponse.model_validate(order))

@router.post("/{order_id}/cancel", response_model=DataResponse)
async def cancel_order(
    order_id: int,
    request: Request,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """取消订单"""
    order = order_service.cancel(db, order_id, current_user.id)
    
    # 记录日志
    log_service.log_action(
        db, current_user.id, current_user.username, "取消订单", "订单",
        f"取消订单 {order.order_no}",
        request.client.host if request.client else ""
    )
    
    return DataResponse(
        message="订单已取消",
        data=OrderResponse.model_validate(order)
    )

from ..schemas.order import OrderCreate, OrderFromCart, OrderResponse, PaymentRequest

# ...

@router.post("/{order_id}/pay", response_model=DataResponse)
async def pay_order(
    order_id: int,
    payment_data: PaymentRequest,
    request: Request,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """支付订单"""
    order = order_service.pay_order(db, order_id, current_user.id, payment_data.payment_method)
    
    # 记录日志
    log_service.log_action(
        db, current_user.id, current_user.username, "支付订单", "订单",
        f"支付订单 {order.order_no}，金额 {order.total_amount/100} 元",
        request.client.host if request.client else ""
    )
    
    return DataResponse(
        message="支付成功",
        data=OrderResponse.model_validate(order)
    )

@router.post("/{order_id}/confirm", response_model=DataResponse)
async def confirm_receive(
    order_id: int,
    request: Request,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """确认收货"""
    order = order_service.confirm_receive(db, order_id, current_user.id)
    
    # 记录日志
    log_service.log_action(
        db, current_user.id, current_user.username, "确认收货", "订单",
        f"确认收货 {order.order_no}",
        request.client.host if request.client else ""
    )
    
    return DataResponse(
        message="确认收货成功",
        data=OrderResponse.model_validate(order)
    )
