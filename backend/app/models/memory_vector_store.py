"""
记忆向量存储模型
"""
from sqlalchemy import Column, String, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.core.database import Base


class MemoryVectorStore(Base):
    """
    记忆向量存储模型
    """
    __tablename__ = "memory_vector_store"

    id = Column(String(36), primary_key=True, index=True, comment="主键ID")
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, comment="用户ID")
    memory_item_id = Column(String(36), ForeignKey("memory_items.id"), nullable=False, comment="记忆条目ID")
    embedding = Column(String(50), comment="向量嵌入（存储为字符串格式）")
    created_at = Column(String(50), nullable=False, comment="创建时间")

    # 关系
    user = relationship("User")
    memory_item = relationship("MemoryItem", back_populates="vector_stores")

    # 索引
    __table_args__ = (
        Index('idx_memory_vector_store_user_id', 'user_id'),
    )