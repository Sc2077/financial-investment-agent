"""
投资分析API路由
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.models.user import User
from app.services.investment_service import InvestmentService
from app.schemas.investment import (
    MarketAnalyzeRequest,
    InvestmentRecommendation,
    RecommendationRequest,
    InvestmentRecommendationResponse
)

router = APIRouter(prefix="/investment", tags=["投资分析"])


@router.post("/analyze")
async def analyze_market(
    request: MarketAnalyzeRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    执行市场分析
    
    - **symbol**: 交易品种代码
    - **timeframe**: 时间框架
    
    返回市场趋势、技术指标、价格统计等分析结果
    """
    investment_service = InvestmentService(db)
    result = await investment_service.analyze_market(
        request.symbol,
        request.timeframe
    )
    
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result["error"]
        )
    
    return result


@router.post("/recommendations", response_model=InvestmentRecommendation)
async def generate_recommendation(
    request: RecommendationRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    生成投资建议
    
    - **symbol**: 交易品种代码
    - **risk_level**: 风险偏好（conservative, moderate, aggressive）
    
    返回基于市场分析的投资建议
    """
    investment_service = InvestmentService(db)
    # 如果没有用户，使用默认用户ID
    user_id = current_user.id if current_user else "anonymous"
    recommendation = await investment_service.generate_recommendation(
        user_id,
        request.symbol,
        request.risk_level
    )
    
    return recommendation


@router.get("/recommendations", response_model=List[InvestmentRecommendationResponse])
async def get_recommendations(
    symbol: str = Query(default=None, description="交易品种代码（可选）"),
    skip: int = Query(default=0, ge=0, description="跳过数量"),
    limit: int = Query(default=100, ge=1, le=100, description="返回数量限制"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取投资建议列表
    """
    investment_service = InvestmentService(db)
    # 如果没有用户，使用默认用户ID
    user_id = current_user.id if current_user else "anonymous"
    return await investment_service.get_recommendations(
        user_id,
        symbol,
        skip,
        limit
    )


@router.get("/recommendations/{recommendation_id}", response_model=InvestmentRecommendationResponse)
async def get_recommendation(
    recommendation_id: str,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取投资建议详情
    """
    investment_service = InvestmentService(db)
    # 如果没有用户，使用默认用户ID
    user_id = current_user.id if current_user else "anonymous"
    try:
        return await investment_service.get_recommendation(recommendation_id, user_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )