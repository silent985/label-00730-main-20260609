"""
订单服务
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime
import uuid
from ..models.order import Order, OrderItem
from ..models.game import Game
from ..models.cart import CartItem
from ..schemas.order import OrderCreate, OrderFromCart, OrderUpdate
from .game_service import game_service
from .user_service import user_service

class OrderService:
    """订单服务类"""
    
    @staticmethod
    def generate_order_no() -> str:
        """生成订单号"""
        return f"GS{datetime.now().strftime('%Y%m%d%H%M%S')}{str(uuid.uuid4())[:8].upper()}"
    
    @staticmethod
    def get_by_id(db: Session, order_id: int) -> Order:
        """根据ID获取订单"""
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise HTTPException(status_code=404, detail="订单不存在")
        return order
    
    @staticmethod
    def get_by_order_no(db: Session, order_no: str) -> Order:
        """根据订单号获取订单"""
        order = db.query(Order).filter(Order.order_no == order_no).first()
        if not order:
            raise HTTPException(status_code=404, detail="订单不存在")
        return order
    
    @staticmethod
    def get_user_orders(db: Session, user_id: int, page: int = 1, 
                        page_size: int = 10, status: str = None):
        """获取用户订单列表"""
        query = db.query(Order).filter(Order.user_id == user_id)
        if status:
            query = query.filter(Order.status == status)
        total = query.count()
        orders = query.order_by(Order.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return orders, total
    
    @staticmethod
    def get_all(db: Session, page: int = 1, page_size: int = 10, 
                status: str = None, keyword: str = None):
        """获取所有订单（管理员）"""
        query = db.query(Order)
        if status:
            query = query.filter(Order.status == status)
        if keyword:
            query = query.filter(Order.order_no.contains(keyword))
        total = query.count()
        orders = query.order_by(Order.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return orders, total
    
    @staticmethod
    def create(db: Session, user_id: int, order_data: OrderCreate) -> Order:
        """创建订单"""
        # 计算总金额并验证库存
        total_amount = 0
        order_items = []
        
        for item in order_data.items:
            game = game_service.get_by_id(db, item.game_id)
            if game.stock < item.quantity:
                raise HTTPException(status_code=400, detail=f"游戏 {game.name} 库存不足")
            
            item_price = game.price * item.quantity
            total_amount += item_price
            
            order_items.append({
                "game_id": game.id,
                "game_name": game.name,
                "game_cover": game.cover_image,
                "price": game.price,
                "quantity": item.quantity
            })
        
        user = user_service.get_by_id(db, user_id)
        
        # 创建订单
        order = Order(
            order_no=OrderService.generate_order_no(),
            user_id=user_id,
            total_amount=total_amount,
            payment_method=order_data.payment_method or "alipay",
            remark=order_data.remark or ""
        )
        db.add(order)
        db.flush()
        
        # 创建订单项
        for item_data in order_items:
            order_item = OrderItem(order_id=order.id, **item_data)
            db.add(order_item)
        
        # 扣除库存
        for item in order_data.items:
            game_service.decrease_stock(db, item.game_id, item.quantity)
        
        # 保持 pending 状态，稍后支付
        
        db.commit()
        db.refresh(order)
        return order
    
    @staticmethod
    def create_from_cart(db: Session, user_id: int, cart_data: OrderFromCart) -> Order:
        """从购物车创建订单"""
        # 获取购物车项
        cart_items = db.query(CartItem).filter(
            CartItem.id.in_(cart_data.cart_item_ids),
            CartItem.user_id == user_id
        ).all()
        
        if not cart_items:
            raise HTTPException(status_code=400, detail="购物车为空")
        
        # 转换为订单创建格式
        from ..schemas.order import OrderItemBase
        items = [
            OrderItemBase(game_id=item.game_id, quantity=item.quantity)
            for item in cart_items
        ]
        
        order_data = OrderCreate(
            items=items,
            payment_method=cart_data.payment_method,
            remark=cart_data.remark
        )
        
        # 创建订单
        order = OrderService.create(db, user_id, order_data)
        
        # 清空已下单的购物车项
        for item in cart_items:
            db.delete(item)
        db.commit()
        
        return order
    
    @staticmethod
    def update_status(db: Session, order_id: int, status: str) -> Order:
        """更新订单状态"""
        order = OrderService.get_by_id(db, order_id)
        order.status = status
        if status == "paid":
            order.paid_at = datetime.utcnow()
        db.commit()
        db.refresh(order)
        return order
    
    @staticmethod
    def pay_order(db: Session, order_id: int, user_id: int, payment_method: str = "alipay") -> Order:
        """支付订单"""
        order = OrderService.get_by_id(db, order_id)
        
        # 验证权限
        if order.user_id != user_id:
            raise HTTPException(status_code=403, detail="无权操作此订单")
        
        if order.status != "pending":
            raise HTTPException(status_code=400, detail="订单状态不允许支付")
            
        # 更新支付方式
        order.payment_method = payment_method
        
        # 更新订单状态，支付后自动模拟发货
        order.status = "shipped"
        order.paid_at = datetime.utcnow()
        
        db.commit()
        db.refresh(order)
        return order
    
    @staticmethod
    def confirm_receive(db: Session, order_id: int, user_id: int) -> Order:
        """确认收货"""
        order = OrderService.get_by_id(db, order_id)
        
        # 验证权限
        if order.user_id != user_id:
            raise HTTPException(status_code=403, detail="无权操作此订单")
        
        if order.status != "shipped":
            raise HTTPException(status_code=400, detail="订单状态不允许确认收货")
        
        order.status = "completed"
        db.commit()
        db.refresh(order)
        return order
    
    @staticmethod
    def cancel(db: Session, order_id: int, user_id: int = None) -> Order:
        """取消订单"""
        order = OrderService.get_by_id(db, order_id)
        
        # 验证权限
        if user_id and order.user_id != user_id:
            raise HTTPException(status_code=403, detail="无权操作此订单")
        
        if order.status not in ["pending", "shipped"]:
            raise HTTPException(status_code=400, detail="订单状态不允许取消")
        
        # 恢复库存
        for item in order.items:
            game = db.query(Game).filter(Game.id == item.game_id).first()
            if game:
                game.stock += item.quantity
                game.sales -= item.quantity
        
        order.status = "cancelled"
        db.commit()
        db.refresh(order)
        return order

order_service = OrderService()
