"""
评价路由
"""
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..core.security import get_current_user
from ..schemas.review import ReviewCreate, ReviewResponse, ReviewSummary
from ..schemas.common import PageResponse, DataResponse
from ..services.review_service import review_service
from ..services.log_service import log_service

router = APIRouter(prefix="/reviews", tags=["评价"])

@router.post("", response_model=DataResponse)
async def create_review(
    review_data: ReviewCreate,
    request: Request,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建评价"""
    review = review_service.create_review(db, current_user.id, review_data)

    log_service.log_action(
        db, current_user.id, current_user.username, "评价", "评价",
        f"评价游戏ID {review_data.game_id}，评分 {review_data.rating}",
        request.client.host if request.client else ""
    )

    return DataResponse(
        message="评价成功",
        data=ReviewResponse.model_validate(review).model_dump() | {
            "username": current_user.username,
            "nickname": current_user.nickname
        }
    )

@router.get("/game/{game_id}", response_model=PageResponse)
async def get_game_reviews(
    game_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """获取游戏评价列表"""
    reviews, total = review_service.get_game_reviews(db, game_id, page, page_size)
    return PageResponse(
        data=reviews,
        total=total,
        page=page,
        page_size=page_size
    )

@router.get("/game/{game_id}/summary", response_model=DataResponse)
async def get_game_review_summary(
    game_id: int,
    db: Session = Depends(get_db)
):
    """获取游戏评价汇总"""
    summary = review_service.get_game_review_summary(db, game_id)
    return DataResponse(data=summary.model_dump())

@router.get("/check/{game_id}", response_model=DataResponse)
async def check_can_review(
    game_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """检查当前用户是否可以评价某游戏"""
    result = review_service.check_can_review(db, current_user.id, game_id)
    return DataResponse(data=result)
