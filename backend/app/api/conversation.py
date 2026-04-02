"""
对话API路由
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.models.user import User
from app.models.conversation import Conversation, Message
from app.services.conversation_service import ConversationService
from app.services.agent_service import agent_service
from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
    MessageCreate,
    MessageResponse,
    ChatRequest
)

router = APIRouter(prefix="/conversations", tags=["对话"])


@router.post("", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    conversation_data: ConversationCreate,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    创建对话
    
    - **title**: 对话标题（可选）
    """
    conv_service = ConversationService(db)
    # 如果没有用户，使用默认用户ID
    user_id = current_user.id if current_user else "anonymous"
    return await conv_service.create_conversation(user_id, conversation_data)


@router.get("", response_model=List[ConversationResponse])
async def get_conversations(
    skip: int = Query(default=0, ge=0, description="跳过数量"),
    limit: int = Query(default=100, ge=1, le=100, description="返回数量限制"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户的对话列表
    """
    conv_service = ConversationService(db)
    # 如果没有用户，使用默认用户ID
    user_id = current_user.id if current_user else "anonymous"
    return await conv_service.get_conversations(user_id, skip, limit)


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: str,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取对话详情
    """
    conv_service = ConversationService(db)
    # 如果没有用户，使用默认用户ID
    user_id = current_user.id if current_user else "anonymous"
    conversation = await conv_service.get_conversation(conversation_id, user_id)
    
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="对话不存在"
        )
    
    return conversation


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: str,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    删除对话
    """
    conv_service = ConversationService(db)
    # 如果没有用户，使用默认用户ID
    user_id = current_user.id if current_user else "anonymous"
    success = await conv_service.delete_conversation(conversation_id, user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="对话不存在"
        )
    
    return None


@router.get("/{conversation_id}/messages", response_model=List[MessageResponse])
async def get_messages(
    conversation_id: str,
    skip: int = Query(default=0, ge=0, description="跳过数量"),
    limit: int = Query(default=100, ge=1, le=100, description="返回数量限制"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取对话的消息列表
    """
    conv_service = ConversationService(db)
    # 如果没有用户，使用默认用户ID
    user_id = current_user.id if current_user else "anonymous"
    return await conv_service.get_messages(conversation_id, user_id, skip, limit)


@router.post("/{conversation_id}/chat")
async def chat(
    conversation_id: str,
    request: ChatRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    发送消息（流式响应）
    
    - **question**: 用户问题
    - **thread_id**: 会话ID（可选，默认使用conversation_id）
    """
    import json
    
    conv_service = ConversationService(db)
    
    # 如果没有用户，使用默认用户ID
    user_id = current_user.id if current_user else "anonymous"
    
    # 验证对话属于当前用户
    conversation = await conv_service.get_conversation(conversation_id, user_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="对话不存在"
        )
    
    # 保存用户消息
    user_message = MessageCreate(
        conversation_id=conversation_id,
        role="user",
        content=request.question
    )
    await conv_service.create_message(user_message)
    
    # 获取对话历史
    chat_history = await conv_service.get_chat_history(conversation_id)
    
    # 生成流式响应
    async def generate():
        """生成流式响应"""
        full_response = ""
        
        try:
            async for chunk in agent_service.chat(
                message=request.question,
                thread_id=request.thread_id or conversation_id,
                chat_history=chat_history
            ):
                full_response += chunk
                # 发送SSE格式数据
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"
            
            # 保存助手消息
            assistant_message = MessageCreate(
                conversation_id=conversation_id,
                role="assistant",
                content=full_response
            )
            await conv_service.create_message(assistant_message)
            
            # 发送完成信号
            yield f"data: {json.dumps({'done': True})}\n\n"
        
        except Exception as e:
            # 发送错误信号
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.post("/{conversation_id}/chat/sync", response_model=dict)
async def chat_sync(
    conversation_id: str,
    request: ChatRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    发送消息（同步响应）
    
    - **question**: 用户问题
    - **thread_id**: 会话ID（可选）
    """
    import json
    
    conv_service = ConversationService(db)
    
    # 如果没有用户，使用默认用户ID
    user_id = current_user.id if current_user else "anonymous"
    
    # 验证对话属于当前用户
    conversation = await conv_service.get_conversation(conversation_id, user_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="对话不存在"
        )
    
    # 保存用户消息
    user_message = MessageCreate(
        conversation_id=conversation_id,
        role="user",
        content=request.question
    )
    await conv_service.create_message(user_message)
    
    # 获取对话历史
    chat_history = await conv_service.get_chat_history(conversation_id)
    
    # 生成同步响应
    try:
        response = await agent_service.chat_sync(
            message=request.question,
            thread_id=request.thread_id or conversation_id,
            chat_history=chat_history
        )
        
        # 保存助手消息
        assistant_message = MessageCreate(
            conversation_id=conversation_id,
            role="assistant",
            content=response
        )
        await conv_service.create_message(assistant_message)
        
        return {
            "response": response,
            "conversation_id": conversation_id
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"处理请求失败: {str(e)}"
        )