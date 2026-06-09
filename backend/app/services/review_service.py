"""
评价服务
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException
from sqlalchemy import func
from ..models.review import Review
from ..models.order import Order, OrderItem
from ..models.user import User
from ..schemas.review import ReviewCreate, ReviewResponse, ReviewSummary

class ReviewService:
    """评价服务类"""

    @staticmethod
    def create_review(db: Session, user_id: int, review_data: ReviewCreate) -> Review:
        """创建评价"""
        game_id = review_data.game_id

        has_completed_order = db.query(OrderItem).join(
            Order, OrderItem.order_id == Order.id
        ).filter(
            Order.user_id == user_id,
            Order.status == "completed",
            OrderItem.game_id == game_id
        ).first()

        if not has_completed_order:
            raise HTTPException(status_code=403, detail="仅已购买且已完成订单的用户可评价")

        existing = db.query(Review).filter(
            Review.user_id == user_id,
            Review.game_id == game_id
        ).first()

        if existing:
            raise HTTPException(status_code=400, detail="每个游戏仅可评价一次")

        review = Review(
            user_id=user_id,
            game_id=game_id,
            rating=review_data.rating,
            content=review_data.content or ""
        )
        db.add(review)
        db.commit()
        db.refresh(review)
        return review

    @staticmethod
    def get_game_reviews(db: Session, game_id: int, page: int = 1, page_size: int = 10):
        """获取游戏评价列表"""
        query = db.query(Review).filter(Review.game_id == game_id)
        total = query.count()
        reviews = query.order_by(Review.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        result = []
        for r in reviews:
            user = db.query(User).filter(User.id == r.user_id).first()
            resp = ReviewResponse.model_validate(r)
            resp_dict = resp.model_dump()
            resp_dict["username"] = user.username if user else "未知用户"
            resp_dict["nickname"] = user.nickname if user else "未知用户"
            result.append(resp_dict)

        return result, total

    @staticmethod
    def get_game_review_summary(db: Session, game_id: int) -> ReviewSummary:
        """获取游戏评价汇总"""
        result = db.query(
            func.avg(Review.rating),
            func.count(Review.id)
        ).filter(Review.game_id == game_id).first()

        avg_rating = round(result[0], 1) if result[0] else 0.0
        total_count = result[1] or 0

        return ReviewSummary(average_rating=avg_rating, total_count=total_count)

    @staticmethod
    def check_can_review(db: Session, user_id: int, game_id: int) -> dict:
        """检查用户是否可以评价某游戏"""
        has_completed_order = db.query(OrderItem).join(
            Order, OrderItem.order_id == Order.id
        ).filter(
            Order.user_id == user_id,
            Order.status == "completed",
            OrderItem.game_id == game_id
        ).first()

        has_reviewed = db.query(Review).filter(
            Review.user_id == user_id,
            Review.game_id == game_id
        ).first()

        return {
            "can_review": has_completed_order is not None and has_reviewed is None,
            "has_purchased": has_completed_order is not None,
            "has_reviewed": has_reviewed is not None
        }

review_service = ReviewService()
