"""
黄金价格API路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user_optional
from app.models.user import User
from app.services.gold_service import GoldService
from app.schemas.gold_price import GoldPrice, PriceHistory, SymbolInfo, TechnicalIndicators

router = APIRouter(prefix="/gold-price", tags=["黄金价格"])


@router.get("/current", response_model=GoldPrice)
async def get_current_price(
    symbol: str = Query(default="GC=F", description="交易品种代码"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前黄金价格
    
    - **symbol**: 交易品种代码（默认：GC=F）
    
    返回实时价格信息，包括开盘价、最高价、最低价、涨跌幅等
    """
    gold_service = GoldService(db, current_user)
    return await gold_service.get_current_price(symbol)


@router.get("/history", response_model=list[PriceHistory])
async def get_historical_prices(
    symbol: str = Query(default="GC=F", description="交易品种代码"),
    period: str = Query(default="1y", description="时间周期"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取历史价格数据
    
    - **symbol**: 交易品种代码（默认：GC=F）
    - **period**: 时间周期（1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max）
    
    返回历史价格数据，包括开盘价、最高价、最低价、收盘价、成交量
    """
    gold_service = GoldService(db, current_user)
    return await gold_service.get_historical_prices(symbol, period)


@router.get("/statistics")
async def get_price_statistics(
    symbol: str = Query(default="GC=F", description="交易品种代码"),
    period: str = Query(default="1y", description="时间周期"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取价格统计数据
    
    - **symbol**: 交易品种代码（默认：GC=F）
    - **period**: 时间周期
    
    返回价格统计数据，包括最高价、最低价、平均价、波动率等
    """
    gold_service = GoldService(db, current_user)
    return await gold_service.get_price_statistics(symbol, period)


@router.get("/symbols", response_model=list[SymbolInfo])
async def get_available_symbols(
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取可用的交易品种
    
    返回所有可用的黄金相关交易品种列表
    """
    gold_service = GoldService(db, current_user)
    return await gold_service.get_available_symbols()


@router.get("/indicators", response_model=TechnicalIndicators)
async def get_technical_indicators(
    symbol: str = Query(default="GC=F", description="交易品种代码"),
    period: str = Query(default="1y", description="时间周期"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    获取技术指标
    
    - **symbol**: 交易品种代码（默认：GC=F）
    - **period**: 时间周期
    
    返回技术指标数据，包括移动平均线（MA）、相对强弱指标（RSI）、MACD等
    """
    gold_service = GoldService(db, current_user)
    indicators = await gold_service.calculate_technical_indicators(symbol, period)
    
    return TechnicalIndicators(
        ma=indicators["ma"],
        macd=indicators["macd"],
        rsi=indicators["rsi"]
    )