"""
文档分块模型（用于RAG）
"""
from sqlalchemy import Column, String, Integer, Text, JSON, Index
from sqlalchemy.dialects.postgresql import ARRAY
from app.core.database import Base


class DocumentChunk(Base):
    """
    文档分块模型
    """
    __tablename__ = "document_chunks"

    id = Column(String(36), primary_key=True, index=True, comment="主键ID")
    collection_name = Column(String(100), nullable=False, comment="集合名称")
    chunk_index = Column(Integer, nullable=False, comment="分块索引")
    content = Column(Text, nullable=False, comment="分块内容")
    embedding = Column(String(50), comment="向量嵌入（存储为字符串格式）")
    meta_data = Column(JSON, comment="元数据")
    created_at = Column(String(50), nullable=False, comment="创建时间")

    # 索引
    __table_args__ = (
        Index('idx_document_chunks_collection', 'collection_name'),
    )