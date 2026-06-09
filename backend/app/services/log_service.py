"""
操作日志服务
"""
from sqlalchemy.orm import Session
from ..models.log import OperationLog
from ..schemas.log import LogCreate

class LogService:
    """日志服务类"""
    
    @staticmethod
    def create(db: Session, log_data: LogCreate) -> OperationLog:
        """创建日志"""
        log = OperationLog(**log_data.model_dump())
        db.add(log)
        db.commit()
        db.refresh(log)
        return log
    
    @staticmethod
    def get_all(db: Session, page: int = 1, page_size: int = 10, 
                module: str = None, action: str = None):
        """获取日志列表"""
        query = db.query(OperationLog)
        if module:
            query = query.filter(OperationLog.module == module)
        if action:
            query = query.filter(OperationLog.action == action)
        total = query.count()
        logs = query.order_by(OperationLog.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return logs, total
    
    @staticmethod
    def log_action(db: Session, user_id: int, username: str, 
                   action: str, module: str, description: str,
                   ip_address: str = "", user_agent: str = ""):
        """记录操作"""
        log_data = LogCreate(
            user_id=user_id,
            username=username,
            action=action,
            module=module,
            description=description,
            ip_address=ip_address,
            user_agent=user_agent
        )
        return LogService.create(db, log_data)

log_service = LogService()
