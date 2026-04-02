"""
新闻资讯API路由
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.models.user import User
from app.services.news_service import NewsService
from app.schemas.news import News, NewsAnalysis, NewsSearchRequest

router = APIRouter(prefix="/news", tags=["新闻资讯"])


@router.get("/latest", response_model=List[News])
async def get_latest_news(
    limit: int = Query(default=10, ge=1, le=50, description="返回数量限制"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取最新新闻
    
    返回最新的黄金相关新闻
    """
    news_service = NewsService(db)
    return await news_service.get_latest_news(limit)


@router.get("/search", response_model=List[News])
async def search_news(
    keyword: str = Query(..., min_length=1, description="搜索关键词"),
    limit: int = Query(default=10, ge=1, le=50, description="返回数量限制"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    搜索新闻
    
    - **keyword**: 搜索关键词
    - **limit**: 返回数量限制
    
    返回匹配关键词的新闻列表
    """
    news_service = NewsService(db)
    return await news_service.search_news(keyword, limit)


@router.post("/analyze", response_model=NewsAnalysis)
async def analyze_news(
    news_ids: List[str] = None,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    分析新闻影响
    
    - **news_ids**: 新闻ID列表（可选，如果不提供则分析最新新闻）
    
    返回新闻对黄金市场的整体影响分析
    """
    news_service = NewsService(db)
    return await news_service.analyze_news(news_ids)


@router.get("/sentiment/{sentiment}", response_model=List[News])
async def get_news_by_sentiment(
    sentiment: str,
    days: int = Query(default=7, ge=1, le=30, description="天数范围"),
    limit: int = Query(default=20, ge=1, le=50, description="返回数量限制"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    根据情感获取新闻
    
    - **sentiment**: 情感倾向（positive/negative/neutral）
    - **days**: 天数范围
    - **limit**: 返回数量限制
    
    返回指定情感倾向的新闻列表
    """
    if sentiment not in ["positive", "negative", "neutral"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="情感倾向必须是 positive、negative 或 neutral"
        )
    
    news_service = NewsService(db)
    return await news_service.get_news_by_sentiment(sentiment, days, limit)


@router.post("/analyze-text")
async def analyze_news_text(
    text: str,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    分析新闻文本的情感
    
    - **text**: 新闻文本
    
    返回情感分析结果
    """
    news_service = NewsService(db)
    result = await news_service.analyze_single_news(text)
    
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result["error"]
        )
    
    return result