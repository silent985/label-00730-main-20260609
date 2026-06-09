"""
评价路由
"""
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..core.security import get_current_user
from ..schemas.review import ReviewCreate, ReviewResponse
from ..schemas.common import PageResponse, DataResponse
from ..services.review_service import review_service
from ..services.log_service import log_service

router = APIRouter(prefix="/reviews", tags=["评价"])

@router.get("/games/{game_id}", response_model=PageResponse)
async def get_game_reviews(
    game_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """获取游戏评价列表"""
    reviews, total = review_service.get_game_reviews(db, game_id, page, page_size)
    return PageResponse(
        data=[review_service.to_response_dict(db, r) for r in reviews],
        total=total,
        page=page,
        page_size=page_size
    )

@router.get("/games/{game_id}/eligibility", response_model=DataResponse)
async def get_review_eligibility(
    game_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """查询当前用户对该游戏的评价资格与是否已评价"""
    can_review = review_service.can_review(db, current_user.id, game_id)
    existed = review_service.get_user_review(db, current_user.id, game_id)
    return DataResponse(data={
        "can_review": can_review and existed is None,
        "has_reviewed": existed is not None,
        "review": review_service.to_response_dict(db, existed) if existed else None
    })

@router.post("", response_model=DataResponse)
async def create_review(
    review_data: ReviewCreate,
    request: Request,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """提交游戏评价"""
    review = review_service.create(db, current_user.id, review_data)

    # 记录日志
    log_service.log_action(
        db, current_user.id, current_user.username, "评价游戏", "评价",
        f"评价游戏ID {review.game_id}，评分 {review.rating}",
        request.client.host if request.client else ""
    )

    return DataResponse(
        message="评价成功",
        data=review_service.to_response_dict(db, review)
    )
