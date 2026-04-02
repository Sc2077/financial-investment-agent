"""
对话管理服务
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from datetime import datetime
from typing import List, Optional
from uuid import uuid4

from app.models.conversation import Conversation
from app.models.message import Message
from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
    MessageCreate,
    MessageResponse
)


class ConversationService:
    """对话管理服务类"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_conversation(
        self,
        user_id: str,
        conversation_data: ConversationCreate
    ) -> Conversation:
        """
        创建对话
        
        Args:
            user_id: 用户ID
            conversation_data: 对话数据
        
        Returns:
            创建的对话对象
        """
        conversation = Conversation(
            id=str(uuid4()),
            user_id=user_id,
            title=conversation_data.title or "新对话"
        )
        
        self.db.add(conversation)
        await self.db.commit()
        await self.db.refresh(conversation)
        
        return conversation
    
    async def get_conversations(
        self,
        user_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Conversation]:
        """
        获取用户的对话列表
        
        Args:
            user_id: 用户ID
            skip: 跳过数量
            limit: 返回数量限制
        
        Returns:
            对话列表
        """
        result = await self.db.execute(
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_conversation(
        self,
        conversation_id: str,
        user_id: str
    ) -> Optional[Conversation]:
        """
        获取对话详情
        
        Args:
            conversation_id: 对话ID
            user_id: 用户ID
        
        Returns:
            对话对象
        """
        result = await self.db.execute(
            select(Conversation)
            .options(selectinload(Conversation.messages))
            .where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        )
        return result.scalar_one_or_none()
    
    async def delete_conversation(
        self,
        conversation_id: str,
        user_id: str
    ) -> bool:
        """
        删除对话
        
        Args:
            conversation_id: 对话ID
            user_id: 用户ID
        
        Returns:
            是否删除成功
        """
        result = await self.db.execute(
            delete(Conversation)
            .where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        )
        await self.db.commit()
        return result.rowcount > 0
    
    async def create_message(
        self,
        message_data: MessageCreate
    ) -> Message:
        """
        创建消息
        
        Args:
            message_data: 消息数据
        
        Returns:
            创建的消息对象
        """
        message = Message(
            id=str(uuid4()),
            conversation_id=message_data.conversation_id,
            role=message_data.role,
            content=message_data.content
        )
        
        self.db.add(message)
        
        # 更新对话的更新时间
        conversation = await self.db.execute(
            select(Conversation).where(Conversation.id == message_data.conversation_id)
        )
        conv = conversation.scalar_one_or_none()
        if conv:
            conv.updated_at = datetime.utcnow()
        
        await self.db.commit()
        await self.db.refresh(message)
        
        return message
    
    async def get_messages(
        self,
        conversation_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Message]:
        """
        获取对话的消息列表
        
        Args:
            conversation_id: 对话ID
            skip: 跳过数量
            limit: 返回数量限制
        
        Returns:
            消息列表
        """
        result = await self.db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_chat_history(
        self,
        conversation_id: str
    ) -> List[dict]:
        """
        获取对话历史（用于Agent）
        
        Args:
            conversation_id: 对话ID
        
        Returns:
            对话历史列表
        """
        messages = await self.get_messages(conversation_id)
        
        history = []
        for msg in messages:
            history.append({
                "role": msg.role,
                "content": msg.content
            })
        
        return history
    
    async def update_conversation_title(
        self,
        conversation_id: str,
        user_id: str,
        title: str
    ) -> Optional[Conversation]:
        """
        更新对话标题
        
        Args:
            conversation_id: 对话ID
            user_id: 用户ID
            title: 新标题
        
        Returns:
            更新后的对话对象
        """
        result = await self.db.execute(
            select(Conversation)
            .where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        )
        conversation = result.scalar_one_or_none()
        
        if conversation:
            conversation.title = title
            conversation.updated_at = datetime.utcnow()
            await self.db.commit()
            await self.db.refresh(conversation)
        
        return conversation