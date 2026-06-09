"""
游戏路由
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from ..core.database import get_db
from ..schemas.game import GameResponse
from ..schemas.common import PageResponse, DataResponse
from ..services.game_service import game_service
from ..services.review_service import review_service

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
    game_data = GameResponse.model_validate(game).model_dump()
    review_summary = review_service.get_game_review_summary(db, game_id)
    game_data["review_summary"] = review_summary.model_dump()
    return DataResponse(data=game_data)
