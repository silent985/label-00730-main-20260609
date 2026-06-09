"""
认证路由
"""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..core.security import create_access_token, get_current_user
from ..schemas.user import UserCreate, UserLogin, UserResponse, Token
from ..schemas.common import DataResponse
from ..services.user_service import user_service
from ..services.log_service import log_service

router = APIRouter(prefix="/auth", tags=["认证"])

@router.post("/register", response_model=Token)
async def register(user_data: UserCreate, request: Request, db: Session = Depends(get_db)):
    """用户注册"""
    user = user_service.create(db, user_data)
    
    # 记录日志
    log_service.log_action(
        db, user.id, user.username, "注册", "用户",
        f"用户 {user.username} 注册成功",
        request.client.host if request.client else ""
    )
    
    # 生成token
    # 生成token
    access_token = create_access_token(data={"sub": str(user.id)})
    return Token(
        access_token=access_token,
        user=UserResponse.model_validate(user)
    )

@router.post("/login", response_model=Token)
async def login(login_data: UserLogin, request: Request, db: Session = Depends(get_db)):
    """用户登录"""
    user = user_service.authenticate(db, login_data.username, login_data.password)
    
    # 记录日志
    log_service.log_action(
        db, user.id, user.username, "登录", "用户",
        f"用户 {user.username} 登录成功",
        request.client.host if request.client else ""
    )
    
    # 生成token
    # 生成token
    access_token = create_access_token(data={"sub": str(user.id)})
    return Token(
        access_token=access_token,
        user=UserResponse.model_validate(user)
    )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user = Depends(get_current_user)):
    """获取当前用户信息"""
    return current_user

@router.post("/logout", response_model=DataResponse)
async def logout(request: Request, current_user = Depends(get_current_user), 
                 db: Session = Depends(get_db)):
    """用户登出"""
    log_service.log_action(
        db, current_user.id, current_user.username, "登出", "用户",
        f"用户 {current_user.username} 登出",
        request.client.host if request.client else ""
    )
    return DataResponse(message="登出成功")
