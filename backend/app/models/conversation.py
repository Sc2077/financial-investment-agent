"""
对话模型
"""
from sqlalchemy import Column, String, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
from app.models.message import Message


class Conversation(BaseModel):
    """
    对话模型
    """
    __tablename__ = "conversations"

    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, comment="用户ID")
    title = Column(String(200), comment="对话标题")

    # 关系
    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")

    # 索引
    __table_args__ = (
        Index('idx_conversation_user_id', 'user_id'),
    )