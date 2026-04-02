"""
对话相关schemas
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class ConversationBase(BaseModel):
    """对话基础schema"""
    title: Optional[str] = Field(None, max_length=200, description="对话标题")


class ConversationCreate(ConversationBase):
    """对话创建schema"""
    pass


class ConversationResponse(ConversationBase):
    """对话响应schema"""
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MessageBase(BaseModel):
    """消息基础schema"""
    content: str = Field(..., description="消息内容")


class MessageCreate(MessageBase):
    """消息创建schema"""
    conversation_id: str = Field(..., description="对话ID")
    role: str = Field(..., description="角色(user/assistant)")


class MessageResponse(MessageBase):
    """消息响应schema"""
    id: str
    conversation_id: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    """聊天请求schema"""
    question: str = Field(..., description="问题")
    thread_id: str = Field(default="default", description="会话ID")