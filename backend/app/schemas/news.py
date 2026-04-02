"""
新闻相关schemas
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class News(BaseModel):
    """新闻schema"""
    id: str
    title: str = Field(..., description="新闻标题")
    url: Optional[str] = Field(None, description="新闻链接")
    source: Optional[str] = Field(None, description="新闻来源")
    published_at: Optional[datetime] = Field(None, description="发布时间")
    content: Optional[str] = Field(None, description="新闻内容")
    sentiment: Optional[str] = Field(None, description="情感倾向(positive/negative/neutral)")


class NewsAnalysis(BaseModel):
    """新闻分析schema"""
    overall_sentiment: str = Field(..., description="整体情感倾向")
    impact: str = Field(..., description="市场影响(positive/negative/neutral)")
    key_points: List[str] = Field(..., description="关键点")
    price_impact: str = Field(..., description="价格影响分析")


class NewsSearchRequest(BaseModel):
    """新闻搜索请求schema"""
    keyword: str = Field(..., description="搜索关键词")
    limit: int = Field(default=10, description="返回数量限制")