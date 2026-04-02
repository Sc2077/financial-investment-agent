"""
黄金价格相关schemas
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from decimal import Decimal


class GoldPrice(BaseModel):
    """黄金价格schema"""
    symbol: str = Field(..., description="交易品种代码")
    price: Decimal = Field(..., description="当前价格")
    change: Decimal = Field(..., description="价格变化")
    change_percent: Decimal = Field(..., description="价格变化百分比")
    timestamp: datetime = Field(..., description="时间戳")
    open: Optional[Decimal] = Field(None, description="开盘价")
    high: Optional[Decimal] = Field(None, description="最高价")
    low: Optional[Decimal] = Field(None, description="最低价")
    volume: Optional[int] = Field(None, description="成交量")
    currency: Optional[str] = Field(None, description="货币")


class PriceHistory(BaseModel):
    """价格历史schema"""
    date: str = Field(..., description="日期")
    open: Decimal = Field(..., description="开盘价")
    high: Decimal = Field(..., description="最高价")
    low: Decimal = Field(..., description="最低价")
    close: Decimal = Field(..., description="收盘价")
    volume: int = Field(..., description="成交量")


class SymbolInfo(BaseModel):
    """交易品种信息schema"""
    symbol: str = Field(..., description="交易品种代码")
    name: str = Field(..., description="品种名称")
    description: str = Field(..., description="品种描述")


class TechnicalIndicators(BaseModel):
    """技术指标schema"""
    ma: List[float] = Field(..., description="移动平均线")
    macd: float = Field(..., description="MACD")
    rsi: float = Field(..., description="RSI")


class MarketAnalysis(BaseModel):
    """市场分析schema"""
    trend: str = Field(..., description="趋势(bullish/bearish/neutral)")
    support_level: Decimal = Field(..., description="支撑位")
    resistance_level: Decimal = Field(..., description="阻力位")
    indicators: TechnicalIndicators = Field(..., description="技术指标")