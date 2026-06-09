"""
购物车路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from ..core.database import get_db
from ..core.security import get_current_user
from ..schemas.cart import CartItemCreate, CartItemUpdate, CartItemResponse
from ..schemas.game import GameResponse
from ..schemas.common import DataResponse
from ..services.cart_service import cart_service

router = APIRouter(prefix="/cart", tags=["购物车"])

@router.get("", response_model=DataResponse)
async def get_cart(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取购物车"""
    items = cart_service.get_user_cart(db, current_user.id)
    result = []
    for item in items:
        item_dict = CartItemResponse.model_validate(item).model_dump()
        if item.game:
            item_dict["game"] = GameResponse.model_validate(item.game).model_dump()
        result.append(item_dict)
    return DataResponse(data=result)

@router.post("", response_model=DataResponse)
async def add_to_cart(
    item_data: CartItemCreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """添加到购物车"""
    item = cart_service.add_item(db, current_user.id, item_data)
    return DataResponse(message="添加成功", data=CartItemResponse.model_validate(item))

@router.put("/{item_id}", response_model=DataResponse)
async def update_cart_item(
    item_id: int,
    update_data: CartItemUpdate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新购物车项"""
    item = cart_service.update_quantity(db, item_id, current_user.id, update_data)
    if item is None:
        return DataResponse(message="已删除")
    return DataResponse(message="更新成功", data=CartItemResponse.model_validate(item))

@router.delete("/{item_id}", response_model=DataResponse)
async def remove_cart_item(
    item_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除购物车项"""
    cart_service.remove_item(db, item_id, current_user.id)
    return DataResponse(message="删除成功")

@router.delete("", response_model=DataResponse)
async def clear_cart(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """清空购物车"""
    cart_service.clear_cart(db, current_user.id)
    return DataResponse(message="购物车已清空")
