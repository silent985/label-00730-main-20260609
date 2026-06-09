"""
用户服务
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from ..models.user import User
from ..schemas.user import UserCreate, UserUpdate, UserAdminUpdate
from ..core.security import get_password_hash, verify_password

class UserService:
    """用户服务类"""
    
    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User:
        """根据ID获取用户"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        return user
    
    @staticmethod
    def get_by_username(db: Session, username: str) -> User:
        """根据用户名获取用户"""
        return db.query(User).filter(User.username == username).first()
    
    @staticmethod
    def get_by_email(db: Session, email: str) -> User:
        """根据邮箱获取用户"""
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def get_all(db: Session, page: int = 1, page_size: int = 10, keyword: str = None):
        """获取用户列表"""
        query = db.query(User)
        if keyword:
            query = query.filter(
                (User.username.contains(keyword)) | 
                (User.nickname.contains(keyword)) |
                (User.email.contains(keyword))
            )
        total = query.count()
        users = query.offset((page - 1) * page_size).limit(page_size).all()
        return users, total
    
    @staticmethod
    def create(db: Session, user_data: UserCreate) -> User:
        """创建用户"""
        # 检查用户名是否存在
        if UserService.get_by_username(db, user_data.username):
            raise HTTPException(status_code=400, detail="用户名已存在")
        # 检查邮箱是否存在
        if UserService.get_by_email(db, user_data.email):
            raise HTTPException(status_code=400, detail="邮箱已被注册")
        
        user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=get_password_hash(user_data.password),
            nickname=user_data.nickname or "游戏玩家"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def authenticate(db: Session, username: str, password: str) -> User:
        """用户认证"""
        user = UserService.get_by_username(db, username)
        if not user:
            raise HTTPException(status_code=401, detail="用户名或密码错误")
        if not verify_password(password, user.hashed_password):
            raise HTTPException(status_code=401, detail="用户名或密码错误")
        if not user.is_active:
            raise HTTPException(status_code=403, detail="账户已被禁用")
        return user
    
    @staticmethod
    def update(db: Session, user_id: int, user_data: UserUpdate) -> User:
        """更新用户"""
        user = UserService.get_by_id(db, user_id)
        update_data = user_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(user, key, value)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def admin_update(db: Session, user_id: int, user_data: UserAdminUpdate) -> User:
        """管理员更新用户"""
        user = UserService.get_by_id(db, user_id)
        update_data = user_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(user, key, value)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def delete(db: Session, user_id: int) -> bool:
        """删除用户"""
        user = UserService.get_by_id(db, user_id)
        db.delete(user)
        db.commit()
        return True
    
user_service = UserService()
