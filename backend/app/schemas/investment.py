"""
投资建议相关schemas
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from decimal import Decimal


class InvestmentRecommendationCreate(BaseModel):
    """投资建议创建schema"""
    symbol: str = Field(..., description="交易品种代码")
    recommendation_type: str = Field(..., description="建议类型(buy/sell/hold)")
    target_price: Optional[Decimal] = Field(None, description="目标价格")
    risk_level: str = Field(..., description="风险等级(low/medium/high)")
    reason: str = Field(..., description="建议理由")


class InvestmentRecommendationResponse(InvestmentRecommendationCreate):
    """投资建议响应schema"""
    id: str
    user_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class InvestmentRecommendation(BaseModel):
    """投资建议schema"""
    id: str
    symbol: str
    type: str = Field(..., description="建议类型")
    target_price: Optional[Decimal]
    risk_level: str
    reason: str
    confidence: float = Field(..., description="置信度")


class MarketAnalyzeRequest(BaseModel):
    """市场分析请求schema"""
    symbol: str = Field(..., description="交易品种代码")
    timeframe: str = Field(default="1m", description="时间框架")


class RecommendationRequest(BaseModel):
    """推荐请求schema"""
    symbol: str = Field(..., description="交易品种代码")
    risk_level: str = Field(default="moderate", description="风险偏好(conservative/moderate/aggressive)")