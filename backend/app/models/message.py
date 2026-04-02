"""
消息模型
"""
from sqlalchemy import Column, String, ForeignKey, Text, Index
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class Message(BaseModel):
    """
    消息模型
    """
    __tablename__ = "messages"

    conversation_id = Column(String(36), ForeignKey("conversations.id"), nullable=False, comment="对话ID")
    role = Column(String(20), nullable=False, comment="角色(user/assistant)")
    content = Column(Text, nullable=False, comment="消息内容")

    # 关系
    conversation = relationship("Conversation", back_populates="messages")

    # 索引
    __table_args__ = (
        Index('idx_message_conversation_id', 'conversation_id'),
    )