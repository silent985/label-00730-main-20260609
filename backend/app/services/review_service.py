"""
评价服务
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException
from ..models.review import Review
from ..models.order import Order, OrderItem
from ..models.game import Game
from ..models.user import User
from ..schemas.review import ReviewCreate

class ReviewService:
    """评价服务类"""
    
    @staticmethod
    def get_by_id(db: Session, review_id: int) -> Review:
        """根据ID获取评价"""
        review = db.query(Review).filter(Review.id == review_id).first()
        if not review:
            raise HTTPException(status_code=404, detail="评价不存在")
        return review
    
    @staticmethod
    def get_game_reviews(db: Session, game_id: int, page: int = 1, page_size: int = 10):
        """获取游戏的评价列表"""
        query = db.query(Review).filter(Review.game_id == game_id)
        total = query.count()
        reviews = query.order_by(Review.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
        
        result = []
        for review in reviews:
            user = db.query(User).filter(User.id == review.user_id).first()
            review_dict = {
                "id": review.id,
                "user_id": review.user_id,
                "game_id": review.game_id,
                "order_id": review.order_id,
                "rating": review.rating,
                "content": review.content,
                "created_at": review.created_at,
                "user_nickname": user.nickname if user else "游戏玩家",
                "user_avatar": user.avatar if user else "/assets/avatar.png"
            }
            result.append(review_dict)
        
        avg_rating = db.query(func.avg(Review.rating)).filter(Review.game_id == game_id).scalar()
        
        return result, total, float(avg_rating) if avg_rating else None
    
    @staticmethod
    def get_user_review_for_game(db: Session, user_id: int, game_id: int) -> Review:
        """获取用户对某游戏的评价"""
        return db.query(Review).filter(
            Review.user_id == user_id,
            Review.game_id == game_id
        ).first()
    
    @staticmethod
    def check_user_can_review(db: Session, user_id: int, game_id: int, order_id: int = None):
        """检查用户是否可以评价该游戏"""
        if order_id:
            order = db.query(Order).filter(
                Order.id == order_id,
                Order.user_id == user_id
            ).first()
            if not order:
                raise HTTPException(status_code=404, detail="订单不存在")
            if order.status != "completed":
                raise HTTPException(status_code=400, detail="订单未完成，无法评价")
            
            order_item = db.query(OrderItem).filter(
                OrderItem.order_id == order_id,
                OrderItem.game_id == game_id
            ).first()
            if not order_item:
                raise HTTPException(status_code=400, detail="该订单不包含此游戏")
        else:
            completed_order = db.query(Order).join(OrderItem).filter(
                Order.user_id == user_id,
                Order.status == "completed",
                OrderItem.game_id == game_id
            ).first()
            if not completed_order:
                raise HTTPException(status_code=403, detail="您尚未购买此游戏或订单未完成，无法评价")
        
        existing_review = ReviewService.get_user_review_for_game(db, user_id, game_id)
        if existing_review:
            raise HTTPException(status_code=400, detail="您已评价过该游戏")
        
        return True
    
    @staticmethod
    def create(db: Session, user_id: int, review_data: ReviewCreate) -> Review:
        """创建评价"""
        if not review_data.content or not review_data.content.strip():
            raise HTTPException(status_code=400, detail="评价内容不能为空")
        
        ReviewService.check_user_can_review(
            db, user_id, review_data.game_id, review_data.order_id
        )
        
        game = db.query(Game).filter(Game.id == review_data.game_id).first()
        if not game:
            raise HTTPException(status_code=404, detail="游戏不存在")
        
        review = Review(
            user_id=user_id,
            game_id=review_data.game_id,
            order_id=review_data.order_id,
            rating=review_data.rating,
            content=review_data.content.strip()
        )
        db.add(review)
        db.flush()
        
        avg_rating = db.query(func.avg(Review.rating)).filter(Review.game_id == review_data.game_id).scalar()
        if avg_rating:
            game.rating = round(float(avg_rating), 1)
        
        db.commit()
        db.refresh(review)
        return review
    
    @staticmethod
    def get_user_purchased_games_for_review(db: Session, user_id: int):
        """获取用户已购买可评价的游戏"""
        completed_orders = db.query(Order).filter(
            Order.user_id == user_id,
            Order.status == "completed"
        ).all()
        
        order_items = []
        reviewed_game_ids = [r.game_id for r in db.query(Review).filter(Review.user_id == user_id).all()]
        
        for order in completed_orders:
            for item in order.items:
                if item.game_id not in reviewed_game_ids:
                    game = db.query(Game).filter(Game.id == item.game_id).first()
                    order_items.append({
                        "order_id": order.id,
                        "order_no": order.order_no,
                        "game_id": item.game_id,
                        "game_name": item.game_name,
                        "game_cover": item.game_cover,
                    })
        
        return order_items

review_service = ReviewService()
