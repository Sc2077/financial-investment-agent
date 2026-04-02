"""
数据库基础模型
"""
from datetime import datetime
from sqlalchemy import Column, String, DateTime
from sqlalchemy.orm import declared_attr
from app.core.database import Base


class BaseModel(Base):
    """
    基础模型类，包含通用字段
    """
    __abstract__ = True

    @declared_attr.directive
    def __tablename__(cls) -> str:
        """
        自动生成表名
        """
        return cls.__name__.lower() + 's'

    id = Column(String(36), primary_key=True, index=True, comment="主键ID")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, comment="更新时间")