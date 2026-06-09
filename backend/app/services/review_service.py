"""
评价服务
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException
from sqlalchemy import func
from datetime import datetime
from ..models.review import Review
from ..models.order import Order, OrderItem
from ..models.game import Game
from ..models.user import User
from ..schemas.review import ReviewCreate, ReviewUpdate
from .game_service import game_service

class ReviewService:
    """评价服务类"""
    
    @staticmethod
    def get_by_id(db: Session, review_id: int, include_deleted: bool = False) -> Review:
        """根据ID获取评价"""
        query = db.query(Review).filter(Review.id == review_id)
        if not include_deleted:
            query = query.filter(Review.is_deleted == False)
        review = query.first()
        if not review:
            raise HTTPException(status_code=404, detail="评价不存在")
        return review
    
    @staticmethod
    def get_user_review_for_game(db: Session, user_id: int, game_id: int, include_deleted: bool = False) -> Review:
        """获取用户对某个游戏的评价"""
        query = db.query(Review).filter(
            Review.user_id == user_id,
            Review.game_id == game_id
        )
        if not include_deleted:
            query = query.filter(Review.is_deleted == False)
        return query.first()
    
    @staticmethod
    def get_game_reviews(db: Session, game_id: int, page: int = 1, page_size: int = 10):
        """获取游戏的评价列表"""
        # 验证游戏存在
        game_service.get_by_id(db, game_id)
        
        query = db.query(Review).filter(
            Review.game_id == game_id,
            Review.is_deleted == False
        )
        total = query.count()
        reviews = query.order_by(Review.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        return reviews, total
    
    @staticmethod
    def get_game_reviews_with_user(db: Session, game_id: int, page: int = 1, page_size: int = 10):
        """获取游戏的评价列表（带用户信息）"""
        game_service.get_by_id(db, game_id)
        
        query = db.query(
            Review,
            User.nickname.label('user_nickname'),
            User.avatar.label('user_avatar')
        ).join(User, Review.user_id == User.id).filter(
            Review.game_id == game_id,
            Review.is_deleted == False
        )
        
        total = query.count()
        results = query.order_by(Review.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        reviews_with_user = []
        for review, nickname, avatar in results:
            review_dict = {
                'id': review.id,
                'game_id': review.game_id,
                'user_id': review.user_id,
                'rating': review.rating,
                'content': review.content,
                'created_at': review.created_at,
                'updated_at': review.updated_at,
                'user_nickname': nickname,
                'user_avatar': avatar
            }
            reviews_with_user.append(review_dict)
        
        return reviews_with_user, total
    
    @staticmethod
    def can_user_review(db: Session, user_id: int, game_id: int) -> bool:
        """检查用户是否可以评价游戏（已购买且已完成订单，且未评价过）"""
        # 检查是否已经评价过（包括已删除的，删除后也不能再评价）
        existing_review = ReviewService.get_user_review_for_game(db, user_id, game_id, include_deleted=True)
        if existing_review:
            return False
        
        # 检查是否有已完成的订单包含该游戏
        completed_order = db.query(OrderItem).join(Order).filter(
            Order.user_id == user_id,
            Order.status == "completed",
            OrderItem.game_id == game_id
        ).first()
        
        return completed_order is not None
    
    @staticmethod
    def _update_game_rating(db: Session, game_id: int):
        """更新游戏的平均评分"""
        result = db.query(
            func.avg(Review.rating).label('avg_rating'),
            func.count(Review.id).label('review_count')
        ).filter(
            Review.game_id == game_id,
            Review.is_deleted == False
        ).first()
        
        game = game_service.get_by_id(db, game_id)
        if result.avg_rating is not None:
            game.rating = round(float(result.avg_rating), 1)
        else:
            game.rating = 4.5  # 默认评分
        
        db.commit()
        db.refresh(game)
    
    @staticmethod
    def create(db: Session, user_id: int, review_data: ReviewCreate) -> Review:
        """创建评价"""
        # 验证用户是否可以评价
        if not ReviewService.can_user_review(db, user_id, review_data.game_id):
            raise HTTPException(
                status_code=400, 
                detail="无法评价：请确保已购买并完成订单，且未评价过此游戏"
            )
        
        # 创建评价
        review = Review(
            game_id=review_data.game_id,
            user_id=user_id,
            rating=review_data.rating,
            content=review_data.content or ""
        )
        db.add(review)
        db.commit()
        db.refresh(review)
        
        # 更新游戏评分
        ReviewService._update_game_rating(db, review_data.game_id)
        
        return review
    
    @staticmethod
    def update(db: Session, review_id: int, user_id: int, review_data: ReviewUpdate) -> Review:
        """更新评价"""
        review = ReviewService.get_by_id(db, review_id)
        
        # 验证权限
        if review.user_id != user_id:
            raise HTTPException(status_code=403, detail="无权修改此评价")
        
        update_data = review_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(review, key, value)
        
        db.commit()
        db.refresh(review)
        
        # 更新游戏评分
        ReviewService._update_game_rating(db, review.game_id)
        
        return review
    
    @staticmethod
    def delete(db: Session, review_id: int, user_id: int = None, is_admin: bool = False) -> bool:
        """删除评价（软删除）"""
        review = ReviewService.get_by_id(db, review_id)
        game_id = review.game_id
        
        # 验证权限
        if not is_admin and (user_id is None or review.user_id != user_id):
            raise HTTPException(status_code=403, detail="无权删除此评价")
        
        # 软删除
        review.is_deleted = True
        review.deleted_at = datetime.utcnow()
        db.commit()
        
        # 更新游戏评分
        ReviewService._update_game_rating(db, game_id)
        
        return True
    
    @staticmethod
    def get_user_reviews(db: Session, user_id: int, page: int = 1, page_size: int = 10):
        """获取用户的评价列表"""
        query = db.query(Review).filter(
            Review.user_id == user_id,
            Review.is_deleted == False
        )
        total = query.count()
        reviews = query.order_by(Review.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        return reviews, total

review_service = ReviewService()
