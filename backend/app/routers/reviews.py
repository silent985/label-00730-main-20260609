"""
评价路由
"""
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from typing import Optional
from ..core.database import get_db
from ..core.security import get_current_user
from ..schemas.review import ReviewCreate, ReviewResponse
from ..schemas.common import PageResponse, DataResponse
from ..services.review_service import review_service
from ..services.log_service import log_service

router = APIRouter(prefix="/reviews", tags=["评价"])

@router.get("/game/{game_id}", response_model=DataResponse)
async def get_game_reviews(
    game_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """获取游戏评价列表"""
    reviews, total, avg_rating = review_service.get_game_reviews(db, game_id, page, page_size)
    return DataResponse(data={
        "list": reviews,
        "total": total,
        "page": page,
        "page_size": page_size,
        "avg_rating": avg_rating
    })

@router.post("", response_model=DataResponse)
async def create_review(
    review_data: ReviewCreate,
    request: Request,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建评价"""
    review = review_service.create(db, current_user.id, review_data)
    
    log_service.log_action(
        db, current_user.id, current_user.username, "评价游戏", "评价",
        f"评价游戏ID {review_data.game_id}，评分 {review_data.rating} 星",
        request.client.host if request.client else ""
    )
    
    return DataResponse(
        message="评价成功",
        data=ReviewResponse(
            id=review.id,
            user_id=review.user_id,
            game_id=review.game_id,
            order_id=review.order_id,
            rating=review.rating,
            content=review.content,
            user_nickname=current_user.nickname,
            user_avatar=current_user.avatar,
            created_at=review.created_at
        )
    )

@router.get("/my/can-review", response_model=DataResponse)
async def get_my_can_review_games(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取我可评价的游戏列表"""
    games = review_service.get_user_purchased_games_for_review(db, current_user.id)
    return DataResponse(data=games)

@router.get("/my/check/{game_id}", response_model=DataResponse)
async def check_my_review_status(
    game_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """检查我对某游戏的评价状态"""
    existing_review = review_service.get_user_review_for_game(db, current_user.id, game_id)
    
    can_review = False
    try:
        review_service.check_user_can_review(db, current_user.id, game_id)
        can_review = True
    except:
        can_review = False
    
    return DataResponse(data={
        "can_review": can_review,
        "has_reviewed": existing_review is not None,
        "review": {
            "id": existing_review.id,
            "rating": existing_review.rating,
            "content": existing_review.content,
            "created_at": existing_review.created_at
        } if existing_review else None
    })
