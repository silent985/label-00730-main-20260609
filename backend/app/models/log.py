"""
操作日志模型
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base

class OperationLog(Base):
    """操作日志表"""
    __tablename__ = "operation_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    username = Column(String(50), default="系统")
    action = Column(String(50), nullable=False)  # 操作类型
    module = Column(String(50), default="system")  # 模块
    description = Column(Text, default="")  # 操作描述
    ip_address = Column(String(50), default="")
    user_agent = Column(String(255), default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关联
    user = relationship("User", back_populates="logs")
