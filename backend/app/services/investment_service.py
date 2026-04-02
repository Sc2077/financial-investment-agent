"""
投资分析服务
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
from typing import List
from uuid import uuid4
from decimal import Decimal

from app.models.investment_recommendation import InvestmentRecommendation
from app.schemas.investment import (
    InvestmentRecommendationCreate,
    InvestmentRecommendationResponse,
    InvestmentRecommendation,
    MarketAnalyzeRequest,
    RecommendationRequest
)
from app.utils.yfinance_client import yfinance_client
from app.tools.analysis_tool import (
    analyze_market_trend,
    calculate_technical_indicators,
    generate_investment_recommendation
)
import json


class InvestmentService:
    """投资分析服务类"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def analyze_market(
        self,
        symbol: str,
        timeframe: str = "1m"
    ) -> dict:
        """
        执行市场分析
        
        Args:
            symbol: 交易品种代码
            timeframe: 时间框架
        
        Returns:
            市场分析结果
        """
        try:
            # 获取趋势分析
            trend_result = json.loads(analyze_market_trend(symbol))
            
            # 获取技术指标
            indicators_result = json.loads(calculate_technical_indicators(symbol))
            
            # 获取价格统计
            stats = yfinance_client.get_price_statistics(symbol)
            
            result = {
                "symbol": symbol,
                "timeframe": timeframe,
                "trend": trend_result.get("trend", "neutral"),
                "trend_description": trend_result.get("trend_description", ""),
                "support_level": float(trend_result.get("support_level", 0)),
                "resistance_level": float(trend_result.get("resistance_level", 0)),
                "current_price": trend_result.get("current_price", 0),
                "indicators": {
                    "ma": indicators_result.get("ma", {}),
                    "rsi": indicators_result.get("rsi", 50),
                    "macd": indicators_result.get("macd", {})
                },
                "statistics": {
                    "highest": float(stats.get("highest", 0)),
                    "lowest": float(stats.get("lowest", 0)),
                    "average": float(stats.get("average", 0)),
                    "volatility": float(stats.get("volatility", 0))
                },
                "analysis_summary": f"{trend_result.get('analysis', '')}。RSI为{indicators_result.get('rsi', 50):.2f}。"
            }
            
            return result
        
        except Exception as e:
            return {
                "error": f"市场分析失败: {str(e)}",
                "symbol": symbol,
                "timeframe": timeframe
            }
    
    async def generate_recommendation(
        self,
        user_id: str,
        symbol: str,
        risk_level: str = "moderate"
    ) -> InvestmentRecommendation:
        """
        生成投资建议
        
        Args:
            user_id: 用户ID
            symbol: 交易品种代码
            risk_level: 风险偏好
        
        Returns:
            投资建议
        """
        try:
            # 获取投资建议
            recommendation_data = json.loads(
                generate_investment_recommendation(symbol, risk_level)
            )
            
            # 保存到数据库
            recommendation = InvestmentRecommendation(
                id=str(uuid4()),
                user_id=user_id,
                symbol=symbol,
                recommendation_type=recommendation_data.get("recommendation", "hold"),
                target_price=Decimal(str(recommendation_data.get("target_price", 0))),
                risk_level=risk_level,
                reason=recommendation_data.get("reason", "")
            )
            
            self.db.add(recommendation)
            await self.db.commit()
            await self.db.refresh(recommendation)
            
            return InvestmentRecommendation(
                id=recommendation.id,
                symbol=recommendation.symbol,
                type=recommendation.recommendation_type,
                target_price=recommendation.target_price,
                risk_level=recommendation.risk_level,
                reason=recommendation.reason,
                confidence=recommendation_data.get("confidence", 0.5)
            )
        
        except Exception as e:
            # 返回错误信息
            return InvestmentRecommendation(
                id="",
                symbol=symbol,
                type="hold",
                target_price=Decimal("0"),
                risk_level=risk_level,
                reason=f"生成建议失败: {str(e)}",
                confidence=0.0
            )
    
    async def get_recommendations(
        self,
        user_id: str,
        symbol: str = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[InvestmentRecommendationResponse]:
        """
        获取投资建议列表
        
        Args:
            user_id: 用户ID
            symbol: 交易品种代码（可选）
            skip: 跳过数量
            limit: 返回数量限制
        
        Returns:
            投资建议列表
        """
        query = select(InvestmentRecommendation).where(
            InvestmentRecommendation.user_id == user_id
        )
        
        if symbol:
            query = query.where(InvestmentRecommendation.symbol == symbol)
        
        query = query.order_by(InvestmentRecommendation.created_at.desc())
        query = query.offset(skip).limit(limit)
        
        result = await self.db.execute(query)
        recommendations = result.scalars().all()
        
        return [
            InvestmentRecommendationResponse(
                id=rec.id,
                user_id=rec.user_id,
                symbol=rec.symbol,
                recommendation_type=rec.recommendation_type,
                target_price=rec.target_price,
                risk_level=rec.risk_level,
                reason=rec.reason,
                created_at=rec.created_at
            )
            for rec in recommendations
        ]
    
    async def get_recommendation(
        self,
        recommendation_id: str,
        user_id: str
    ) -> InvestmentRecommendationResponse:
        """
        获取投资建议详情
        
        Args:
            recommendation_id: 建议ID
            user_id: 用户ID
        
        Returns:
            投资建议
        """
        result = await self.db.execute(
            select(InvestmentRecommendation).where(
                InvestmentRecommendation.id == recommendation_id,
                InvestmentRecommendation.user_id == user_id
            )
        )
        rec = result.scalar_one_or_none()
        
        if not rec:
            raise ValueError("投资建议不存在")
        
        return InvestmentRecommendationResponse(
            id=rec.id,
            user_id=rec.user_id,
            symbol=rec.symbol,
            recommendation_type=rec.recommendation_type,
            target_price=rec.target_price,
            risk_level=rec.risk_level,
            reason=rec.reason,
            created_at=rec.created_at
        )