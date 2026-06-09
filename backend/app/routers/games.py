"""
游戏路由
"""
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from typing import Optional, List
from ..core.database import get_db
from ..core.security import get_current_user
from ..schemas.game import GameResponse
from ..schemas.review import ReviewCreate, ReviewUpdate, ReviewResponse, ReviewWithUserResponse
from ..schemas.common import PageResponse, DataResponse
from ..services.game_service import game_service
from ..services.review_service import review_service
from ..services.log_service import log_service

router = APIRouter(prefix="/games", tags=["游戏"])

@router.get("", response_model=PageResponse)
async def get_games(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    keyword: Optional[str] = None,
    category: Optional[str] = None,
    is_featured: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """获取游戏列表"""
    games, total = game_service.get_all(
        db, page, page_size, keyword, category, is_featured
    )
    return PageResponse(
        data=[GameResponse.model_validate(g) for g in games],
        total=total,
        page=page,
        page_size=page_size
    )

@router.get("/featured", response_model=DataResponse)
async def get_featured_games(
    limit: int = Query(6, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """获取推荐游戏"""
    games = game_service.get_featured(db, limit)
    return DataResponse(
        data=[GameResponse.model_validate(g) for g in games]
    )

@router.get("/categories", response_model=DataResponse)
async def get_categories(db: Session = Depends(get_db)):
    """获取游戏分类"""
    categories = game_service.get_categories(db)
    return DataResponse(data=categories)

@router.get("/{game_id}", response_model=DataResponse)
async def get_game(game_id: int, db: Session = Depends(get_db)):
    """获取游戏详情"""
    game = game_service.get_by_id(db, game_id)
    return DataResponse(data=GameResponse.model_validate(game))

@router.get("/{game_id}/reviews", response_model=PageResponse)
async def get_game_reviews(
    game_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """获取游戏评价列表"""
    reviews, total = review_service.get_game_reviews_with_user(
        db, game_id, page, page_size
    )
    return PageResponse(
        data=reviews,
        total=total,
        page=page,
        page_size=page_size
    )

@router.get("/{game_id}/reviews/my", response_model=DataResponse)
async def get_my_review(
    game_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取我对该游戏的评价"""
    review = review_service.get_user_review_for_game(db, current_user.id, game_id)
    if review:
        return DataResponse(data=ReviewResponse.model_validate(review))
    return DataResponse(data=None)

@router.get("/{game_id}/can-review", response_model=DataResponse)
async def check_can_review(
    game_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """检查是否可以评价该游戏"""
    can_review = review_service.can_user_review(db, current_user.id, game_id)
    return DataResponse(data={"can_review": can_review})

@router.post("/{game_id}/reviews", response_model=DataResponse)
async def create_review(
    game_id: int,
    review_data: ReviewCreate,
    request: Request,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建游戏评价"""
    # 确保 game_id 一致
    review_data.game_id = game_id
    
    review = review_service.create(db, current_user.id, review_data)
    
    # 记录日志
    game = game_service.get_by_id(db, game_id)
    log_service.log_action(
        db, current_user.id, current_user.username, "评价游戏", "评价",
        f"评价游戏 {game.name}，评分 {review_data.rating} 分",
        request.client.host if request.client else ""
    )
    
    return DataResponse(
        message="评价成功",
        data=ReviewResponse.model_validate(review)
    )

@router.put("/reviews/{review_id}", response_model=DataResponse)
async def update_review(
    review_id: int,
    review_data: ReviewUpdate,
    request: Request,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新评价"""
    review = review_service.update(db, review_id, current_user.id, review_data)
    
    # 记录日志
    game = game_service.get_by_id(db, review.game_id)
    log_service.log_action(
        db, current_user.id, current_user.username, "更新评价", "评价",
        f"更新对游戏 {game.name} 的评价",
        request.client.host if request.client else ""
    )
    
    return DataResponse(
        message="评价更新成功",
        data=ReviewResponse.model_validate(review)
    )

@router.delete("/reviews/{review_id}", response_model=DataResponse)
async def delete_review(
    review_id: int,
    request: Request,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除评价"""
    review = review_service.get_by_id(db, review_id)
    game = game_service.get_by_id(db, review.game_id)
    
    review_service.delete(db, review_id, current_user.id)
    
    # 记录日志
    log_service.log_action(
        db, current_user.id, current_user.username, "删除评价", "评价",
        f"删除对游戏 {game.name} 的评价",
        request.client.host if request.client else ""
    )
    
    return DataResponse(message="评价删除成功")
