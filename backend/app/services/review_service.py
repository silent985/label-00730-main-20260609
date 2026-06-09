"""
游戏评价服务
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..models.review import Review
from ..models.order import Order, OrderItem
from ..models.user import User
from ..schemas.review import ReviewCreate
from .game_service import game_service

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
    def get_user_review(db: Session, user_id: int, game_id: int) -> Review:
        """获取用户对指定游戏的评价（可能不存在）"""
        return db.query(Review).filter(
            Review.user_id == user_id,
            Review.game_id == game_id
        ).first()

    @staticmethod
    def get_game_reviews(db: Session, game_id: int, page: int = 1, page_size: int = 10):
        """获取某游戏的评价列表"""
        query = db.query(Review).filter(Review.game_id == game_id)
        total = query.count()
        reviews = query.order_by(Review.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        return reviews, total

    @staticmethod
    def can_review(db: Session, user_id: int, game_id: int) -> bool:
        """判断用户是否具备评价资格：已购买且订单已完成"""
        completed_order = db.query(Order).join(OrderItem).filter(
            Order.user_id == user_id,
            Order.status == "completed",
            OrderItem.game_id == game_id
        ).first()
        return completed_order is not None

    @staticmethod
    def create(db: Session, user_id: int, review_data: ReviewCreate) -> Review:
        """创建评价"""
        # 校验评分
        if review_data.rating < 1 or review_data.rating > 5:
            raise HTTPException(status_code=400, detail="评分必须为 1-5 星")

        # 校验文字描述非空（双保险）
        content = (review_data.content or "").strip()
        if not content:
            raise HTTPException(status_code=400, detail="文字描述不能为空")

        # 校验游戏存在
        game = game_service.get_by_id(db, review_data.game_id)

        # 校验是否已购买且订单已完成
        completed_order = db.query(Order).join(OrderItem).filter(
            Order.user_id == user_id,
            Order.status == "completed",
            OrderItem.game_id == review_data.game_id
        ).first()
        if not completed_order:
            raise HTTPException(status_code=403, detail="仅已购买且订单已完成的用户可评价")

        # 校验是否已评价过
        existed = ReviewService.get_user_review(db, user_id, review_data.game_id)
        if existed:
            raise HTTPException(status_code=400, detail="您已评价过该游戏，每个游戏限评价一次")

        review = Review(
            user_id=user_id,
            game_id=review_data.game_id,
            order_id=completed_order.id,
            rating=review_data.rating,
            content=content
        )
        db.add(review)
        db.commit()
        db.refresh(review)

        # 同步刷新游戏评分（取所有评价均值）
        ReviewService._refresh_game_rating(db, game.id)

        return review

    @staticmethod
    def _refresh_game_rating(db: Session, game_id: int):
        """根据评价重新计算游戏评分"""
        reviews = db.query(Review).filter(Review.game_id == game_id).all()
        if not reviews:
            return
        avg = sum(r.rating for r in reviews) / len(reviews)
        game = game_service.get_by_id(db, game_id)
        game.rating = round(avg, 1)
        db.commit()

    @staticmethod
    def to_response_dict(db: Session, review: Review) -> dict:
        """将评价转换为带用户昵称的字典"""
        user = db.query(User).filter(User.id == review.user_id).first()
        return {
            "id": review.id,
            "user_id": review.user_id,
            "game_id": review.game_id,
            "rating": review.rating,
            "content": review.content,
            "created_at": review.created_at,
            "user_nickname": user.nickname if user else ""
        }

review_service = ReviewService()
