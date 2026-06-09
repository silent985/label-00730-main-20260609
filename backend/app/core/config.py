"""
应用配置模块
"""
import os
from typing import List

class Settings:
    """应用配置类"""
    # 项目信息
    PROJECT_NAME: str = "游戏商城"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    
    # 安全配置
    SECRET_KEY: str = os.getenv("SECRET_KEY", "game-store-secret-key-2024-very-secure")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24小时
    
    # 数据库配置
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:////tmp/app.db")
    
    # CORS配置
    CORS_ORIGINS: List[str] = ["*"]

settings = Settings()
