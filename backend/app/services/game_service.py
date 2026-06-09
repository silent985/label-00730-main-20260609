"""
游戏服务
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..models.game import Game
from ..schemas.game import GameCreate, GameUpdate

class GameService:
    """游戏服务类"""
    
    @staticmethod
    def get_by_id(db: Session, game_id: int) -> Game:
        """根据ID获取游戏"""
        game = db.query(Game).filter(Game.id == game_id).first()
        if not game:
            raise HTTPException(status_code=404, detail="游戏不存在")
        return game
    
    @staticmethod
    def get_all(db: Session, page: int = 1, page_size: int = 10, 
                keyword: str = None, category: str = None, 
                is_featured: bool = None, active_only: bool = True):
        """获取游戏列表"""
        query = db.query(Game)
        
        if active_only:
            query = query.filter(Game.is_active == True)
        if keyword:
            query = query.filter(
                (Game.name.contains(keyword)) | 
                (Game.developer.contains(keyword))
            )
        if category:
            query = query.filter(Game.category == category)
        if is_featured is not None:
            query = query.filter(Game.is_featured == is_featured)
        
        total = query.count()
        games = query.order_by(Game.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return games, total
    
    @staticmethod
    def get_featured(db: Session, limit: int = 6):
        """获取推荐游戏"""
        # 先获取标记为推荐的游戏
        games = db.query(Game).filter(
            Game.is_active == True, 
            Game.is_featured == True
        ).limit(limit).all()
        
        # 如果数量不够，从非推荐游戏中补充
        if len(games) < limit:
            needed = limit - len(games)
            existing_ids = [g.id for g in games]
            
            more_games = db.query(Game).filter(
                Game.is_active == True,
                Game.id.notin_(existing_ids)
            ).order_by(Game.rating.desc()).limit(needed).all()
            
            games.extend(more_games)
            
        return games
    
    @staticmethod
    def get_categories(db: Session):
        """获取所有分类"""
        categories = db.query(Game.category).distinct().all()
        return [c[0] for c in categories]
    
    @staticmethod
    def create(db: Session, game_data: GameCreate) -> Game:
        """创建游戏"""
        game = Game(**game_data.model_dump())
        db.add(game)
        db.commit()
        db.refresh(game)
        return game
    
    @staticmethod
    def update(db: Session, game_id: int, game_data: GameUpdate) -> Game:
        """更新游戏"""
        game = GameService.get_by_id(db, game_id)
        update_data = game_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(game, key, value)
        db.commit()
        db.refresh(game)
        return game
    
    @staticmethod
    def delete(db: Session, game_id: int) -> bool:
        """删除游戏"""
        game = GameService.get_by_id(db, game_id)
        db.delete(game)
        db.commit()
        return True
    
    @staticmethod
    def decrease_stock(db: Session, game_id: int, quantity: int) -> Game:
        """减少库存"""
        game = GameService.get_by_id(db, game_id)
        if game.stock < quantity:
            raise HTTPException(status_code=400, detail=f"游戏 {game.name} 库存不足")
        game.stock -= quantity
        game.sales += quantity
        db.commit()
        db.refresh(game)
        return game

game_service = GameService()
