"""
记忆条目模型
"""
from sqlalchemy import Column, String, Text, JSON, Numeric, ARRAY, Index, ForeignKey, Integer
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class MemoryItem(BaseModel):
    """
    记忆条目模型
    """
    __tablename__ = "memory_items"

    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, comment="用户ID")
    type = Column(String(20), nullable=False, comment="记忆类型(PROFILE/TASK/FACT/EPISODIC)")
    text = Column(Text, nullable=False, comment="记忆文本")
    data = Column(JSON, comment="扩展数据")
    importance = Column(Numeric(3, 2), default=1.0, comment="重要性权重")
    tags = Column(ARRAY(String), comment="标签")
    source_session_id = Column(String(36), comment="来源会话ID")
    dedupe_hash = Column(String(64), comment="去重哈希")
    status = Column(Integer, default=1, comment="状态(1-活跃, 0-禁用)")

    # 关系
    user = relationship("User", back_populates="memory_items")
    vector_stores = relationship("MemoryVectorStore", back_populates="memory_item", cascade="all, delete-orphan")

    # 索引
    __table_args__ = (
        Index('idx_memory_items_user_id', 'user_id'),
        Index('idx_memory_items_dedupe_hash', 'dedupe_hash'),
    )