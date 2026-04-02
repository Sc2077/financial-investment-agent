"""
新闻服务
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta
from typing import List
from uuid import uuid4

from app.models.news import News
from app.schemas.news import News, NewsAnalysis, NewsSearchRequest
from app.tools.news_tool import (
    search_gold_news,
    analyze_news_sentiment,
    get_latest_news,
    analyze_news_impact
)
import json


class NewsService:
    """新闻服务类"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_latest_news(
        self,
        limit: int = 10
    ) -> List[News]:
        """
        获取最新新闻
        
        Args:
            limit: 返回数量限制
        
        Returns:
            新闻列表
        """
        try:
            # 从工具获取新闻
            news_data = json.loads(get_latest_news(limit))
            
            # 转换为News对象
            news_list = []
            for item in news_data:
                news = News(
                    id=item.get("id", str(uuid4())),
                    title=item.get("title", ""),
                    url=item.get("url"),
                    source=item.get("source"),
                    published_at=datetime.fromisoformat(item.get("published_at", datetime.now().isoformat())) if item.get("published_at") else None,
                    content=item.get("content"),
                    sentiment=item.get("sentiment")
                )
                news_list.append(news)
            
            return news_list
        
        except Exception as e:
            # 返回空列表
            return []
    
    async def search_news(
        self,
        keyword: str,
        limit: int = 10
    ) -> List[News]:
        """
        搜索新闻
        
        Args:
            keyword: 搜索关键词
            limit: 返回数量限制
        
        Returns:
            新闻列表
        """
        try:
            # 从工具搜索新闻
            news_data = json.loads(search_gold_news(keyword, limit))
            
            # 转换为News对象
            news_list = []
            for item in news_data:
                news = News(
                    id=item.get("id", str(uuid4())),
                    title=item.get("title", ""),
                    url=item.get("url"),
                    source=item.get("source"),
                    published_at=datetime.fromisoformat(item.get("published_at", datetime.now().isoformat())) if item.get("published_at") else None,
                    content=item.get("content"),
                    sentiment=item.get("sentiment")
                )
                news_list.append(news)
            
            return news_list
        
        except Exception as e:
            # 返回空列表
            return []
    
    async def analyze_news(
        self,
        news_ids: List[str] = None
    ) -> NewsAnalysis:
        """
        分析新闻影响
        
        Args:
            news_ids: 新闻ID列表（可选）
        
        Returns:
            新闻分析结果
        """
        try:
            # 从工具分析新闻影响
            analysis_data = json.loads(analyze_news_impact(news_ids))
            
            if "error" in analysis_data:
                return NewsAnalysis(
                    overall_sentiment="neutral",
                    impact="neutral",
                    key_points=[analysis_data["error"]],
                    price_impact="无法确定"
                )
            
            return NewsAnalysis(
                overall_sentiment=analysis_data.get("overall_sentiment", "neutral"),
                impact=analysis_data.get("impact", "neutral"),
                key_points=[
                    analysis_data.get("overall_description", ""),
                    f"积极新闻: {analysis_data.get('positive_count', 0)}条",
                    f"消极新闻: {analysis_data.get('negative_count', 0)}条"
                ],
                price_impact=f"预计对黄金价格产生{analysis_data.get('impact', 'neutral')}影响"
            )
        
        except Exception as e:
            return NewsAnalysis(
                overall_sentiment="neutral",
                impact="neutral",
                key_points=[f"分析失败: {str(e)}"],
                price_impact="无法确定"
            )
    
    async def save_news(self, news_list: List[dict]) -> int:
        """
        保存新闻到数据库
        
        Args:
            news_list: 新闻列表
        
        Returns:
            保存的新闻数量
        """
        saved_count = 0
        
        for item in news_list:
            try:
                # 检查是否已存在
                result = await self.db.execute(
                    select(News).where(News.url == item.get("url"))
                )
                existing = result.scalar_one_or_none()
                
                if not existing:
                    news = News(
                        id=str(uuid4()),
                        title=item.get("title", ""),
                        url=item.get("url"),
                        source=item.get("source"),
                        published_at=datetime.fromisoformat(item.get("published_at", datetime.now().isoformat())) if item.get("published_at") else None,
                        content=item.get("content"),
                        sentiment=item.get("sentiment")
                    )
                    
                    self.db.add(news)
                    saved_count += 1
            
            except Exception:
                # 跳过无法保存的新闻
                continue
        
        if saved_count > 0:
            await self.db.commit()
        
        return saved_count
    
    async def analyze_single_news(
        self,
        news_text: str
    ) -> dict:
        """
        分析单条新闻的情感
        
        Args:
            news_text: 新闻文本
        
        Returns:
            情感分析结果
        """
        try:
            sentiment_data = json.loads(analyze_news_sentiment(news_text))
            return sentiment_data
        except Exception as e:
            return {
                "error": f"分析失败: {str(e)}",
                "sentiment": "neutral",
                "confidence": 0.0
            }
    
    async def get_news_by_sentiment(
        self,
        sentiment: str,
        days: int = 7,
        limit: int = 20
    ) -> List[News]:
        """
        根据情感获取新闻
        
        Args:
            sentiment: 情感倾向（positive/negative/neutral）
            days: 天数范围
            limit: 返回数量限制
        
        Returns:
            新闻列表
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        
        result = await self.db.execute(
            select(News)
            .where(
                News.sentiment == sentiment,
                News.published_at >= cutoff_date
            )
            .order_by(News.published_at.desc())
            .limit(limit)
        )
        
        return result.scalars().all()