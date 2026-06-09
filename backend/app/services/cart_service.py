"""
购物车服务
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..models.cart import CartItem
from ..schemas.cart import CartItemCreate, CartItemUpdate
from .game_service import game_service

class CartService:
    """购物车服务类"""
    
    @staticmethod
    def get_user_cart(db: Session, user_id: int):
        """获取用户购物车"""
        items = db.query(CartItem).filter(CartItem.user_id == user_id).all()
        return items
    
    @staticmethod
    def get_item(db: Session, item_id: int) -> CartItem:
        """获取购物车项"""
        item = db.query(CartItem).filter(CartItem.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="购物车项不存在")
        return item
    
    @staticmethod
    def add_item(db: Session, user_id: int, item_data: CartItemCreate) -> CartItem:
        """添加到购物车"""
        # 验证游戏存在
        game = game_service.get_by_id(db, item_data.game_id)
        if not game.is_active:
            raise HTTPException(status_code=400, detail="游戏已下架")
        
        # 检查是否已在购物车
        existing = db.query(CartItem).filter(
            CartItem.user_id == user_id,
            CartItem.game_id == item_data.game_id
        ).first()
        
        if existing:
            # 更新数量
            existing.quantity += item_data.quantity
            db.commit()
            db.refresh(existing)
            return existing
        
        # 创建新项
        item = CartItem(
            user_id=user_id,
            game_id=item_data.game_id,
            quantity=item_data.quantity
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return item
    
    @staticmethod
    def update_quantity(db: Session, item_id: int, user_id: int, 
                        update_data: CartItemUpdate) -> CartItem:
        """更新购物车项数量"""
        item = CartService.get_item(db, item_id)
        
        if item.user_id != user_id:
            raise HTTPException(status_code=403, detail="无权操作此购物车项")
        
        if update_data.quantity <= 0:
            # 删除项
            db.delete(item)
            db.commit()
            return None
        
        item.quantity = update_data.quantity
        db.commit()
        db.refresh(item)
        return item
    
    @staticmethod
    def remove_item(db: Session, item_id: int, user_id: int) -> bool:
        """删除购物车项"""
        item = CartService.get_item(db, item_id)
        
        if item.user_id != user_id:
            raise HTTPException(status_code=403, detail="无权操作此购物车项")
        
        db.delete(item)
        db.commit()
        return True
    
    @staticmethod
    def clear_cart(db: Session, user_id: int) -> bool:
        """清空购物车"""
        db.query(CartItem).filter(CartItem.user_id == user_id).delete()
        db.commit()
        return True

cart_service = CartService()
