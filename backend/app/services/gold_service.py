"""
黄金价格服务
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from datetime import datetime, timedelta
from typing import List, Dict
from decimal import Decimal
from uuid import uuid4

from app.models.price_history import PriceHistory
from app.utils.yfinance_client import yfinance_client
from app.utils.asset_price_mcp_client import asset_price_mcp_client, AssetPriceMCPClient
from app.schemas.gold_price import GoldPrice, PriceHistory as PriceHistorySchema, SymbolInfo
from app.core.config import settings


class GoldService:
    """黄金价格服务类"""
    
    def __init__(self, db: AsyncSession, user=None):
        self.db = db
        self.user = user
        self.price_source = settings.GOLD_PRICE_SOURCE
        self.enable_fallback = settings.ENABLE_MCP_FALLBACK
    
    async def _get_price_from_source(self, symbol: str, source: str) -> Dict:
        """
        从指定数据源获取价格
        
        Args:
            symbol: 交易品种代码
            source: 数据源 ("tencent" 或 "mcp")
        
        Returns:
            价格信息
        """
        try:
            if source == "mcp":
                async with asset_price_mcp_client as mcp:
                    return await mcp.get_current_price(symbol)
            else:  # tencent
                return yfinance_client.get_current_price(symbol)
        except Exception as e:
            print(f"从 {source} 获取价格失败: {e}")
            return None
    
    async def get_current_price(self, symbol: str = "GC=F") -> GoldPrice:
        """
        获取当前价格
        
        Args:
            symbol: 交易品种代码
        
        Returns:
            当前价格信息
        """
        # 尝试从主数据源获取
        price_data = await self._get_price_from_source(symbol, self.price_source)
        
        # 如果主数据源失败且启用了回退，尝试备用数据源
        if (not price_data or "error" in price_data) and self.enable_fallback:
            fallback_source = "mcp" if self.price_source == "tencent" else "tencent"
            print(f"主数据源 {self.price_source} 失败，尝试备用数据源 {fallback_source}")
            price_data = await self._get_price_from_source(symbol, fallback_source)
        
        # 如果仍然失败，返回默认值
        if not price_data or "error" in price_data:
            raise Exception(f"无法获取 {symbol} 的价格数据")
        
        return GoldPrice(
            symbol=price_data["symbol"],
            price=price_data["price"],
            change=price_data["change"],
            change_percent=price_data["change_percent"],
            timestamp=datetime.fromisoformat(price_data["timestamp"]),
            open=price_data.get("open"),
            high=price_data.get("high"),
            low=price_data.get("low"),
            volume=price_data.get("volume"),
            currency=price_data.get("currency")
        )
    
    async def get_historical_prices(
        self, 
        symbol: str, 
        period: str = "1y"
    ) -> List[PriceHistorySchema]:
        """
        获取历史价格
        
        Args:
            symbol: 交易品种代码
            period: 时间周期
        
        Returns:
            历史价格列表
        """
        # 首先从数据库查询
        result = await self.db.execute(
            select(PriceHistory)
            .where(PriceHistory.symbol == symbol)
            .order_by(PriceHistory.date.desc())
            .limit(1000)
        )
        db_data = result.scalars().all()
        
        # 如果数据库中有足够数据，直接返回
        if db_data and len(db_data) >= 100:
            return [
                PriceHistorySchema(
                    date=item.date.strftime("%Y-%m-%d"),
                    open=item.open_price,
                    high=item.high_price,
                    low=item.low_price,
                    close=item.close_price,
                    volume=item.volume or 0
                )
                for item in reversed(db_data)
            ]
        
        # 否则从Yahoo Finance获取并保存到数据库
        api_data = yfinance_client.get_historical_data(symbol, period)
        
        # 保存到数据库
        for item in api_data:
            # 检查是否已存在
            existing = await self.db.execute(
                select(PriceHistory).where(
                    PriceHistory.symbol == symbol,
                    PriceHistory.date == datetime.strptime(item["date"], "%Y-%m-%d").date()
                )
            )
            if not existing.scalar_one_or_none():
                price_history = PriceHistory(
                    id=str(uuid4()),
                    symbol=symbol,
                    date=datetime.strptime(item["date"], "%Y-%m-%d").date(),
                    open_price=item["open"],
                    high_price=item["high"],
                    low_price=item["low"],
                    close_price=item["close"],
                    volume=item["volume"],
                    created_at=datetime.now().isoformat()
                )
                self.db.add(price_history)
        
        await self.db.commit()
        
        # 转换为schema格式
        return [
            PriceHistorySchema(
                date=item["date"],
                open=item["open"],
                high=item["high"],
                low=item["low"],
                close=item["close"],
                volume=item["volume"]
            )
            for item in api_data
        ]
    
    async def get_price_statistics(self, symbol: str, period: str = "1y") -> Dict:
        """
        获取价格统计数据
        
        Args:
            symbol: 交易品种代码
            period: 时间周期
        
        Returns:
            统计数据
        """
        return yfinance_client.get_price_statistics(symbol, period)
    
    async def get_available_symbols(self) -> List[SymbolInfo]:
        """
        获取可用的交易品种
        
        Returns:
            交易品种列表
        """
        # 尝试从主数据源获取
        try:
            if self.price_source == "mcp":
                async with asset_price_mcp_client as mcp:
                    symbols_data = await mcp.get_available_symbols()
            else:
                symbols_data = yfinance_client.get_available_symbols()
        except Exception as e:
            print(f"从 {self.price_source} 获取交易品种失败: {e}")
            # 如果主数据源失败且启用了回退，尝试备用数据源
            if self.enable_fallback:
                fallback_source = "mcp" if self.price_source == "tencent" else "tencent"
                try:
                    if fallback_source == "mcp":
                        async with asset_price_mcp_client as mcp:
                            symbols_data = await mcp.get_available_symbols()
                    else:
                        symbols_data = yfinance_client.get_available_symbols()
                except Exception as fallback_error:
                    print(f"从备用数据源 {fallback_source} 获取交易品种也失败: {fallback_error}")
                    symbols_data = []
            else:
                symbols_data = []
        
        return [
            SymbolInfo(
                symbol=item["symbol"],
                name=item["name"],
                description=item["description"]
            )
            for item in symbols_data
        ]
    
    async def calculate_technical_indicators(
        self, 
        symbol: str, 
        period: str = "1y"
    ) -> Dict:
        """
        计算技术指标
        
        Args:
            symbol: 交易品种代码
            period: 时间周期
        
        Returns:
            技术指标数据
        """
        data = await self.get_historical_prices(symbol, period)
        
        if len(data) < 20:
            return {"error": "数据不足，无法计算技术指标"}
        
        closes = [float(item["close"]) for item in data]
        
        # 计算移动平均线
        ma_5 = sum(closes[-5:]) / 5
        ma_10 = sum(closes[-10:]) / 10
        ma_20 = sum(closes[-20:]) / 20
        ma_50 = sum(closes[-50:]) / 50 if len(closes) >= 50 else None
        
        # 计算RSI（相对强弱指标）
        rsi = self._calculate_rsi(closes)
        
        # 计算MACD
        macd_data = self._calculate_macd(closes)
        
        return {
            "ma": {
                "ma5": round(ma_5, 2),
                "ma10": round(ma_10, 2),
                "ma20": round(ma_20, 2),
                "ma50": round(ma_50, 2) if ma_50 else None
            },
            "rsi": round(rsi, 2),
            "macd": {
                "macd": round(macd_data["macd"], 2),
                "signal": round(macd_data["signal"], 2),
                "histogram": round(macd_data["histogram"], 2)
            }
        }
    
    def _calculate_rsi(self, prices: List[float], period: int = 14) -> float:
        """
        计算RSI指标
        
        Args:
            prices: 价格列表
            period: 周期
        
        Returns:
            RSI值
        """
        if len(prices) < period + 1:
            return 50.0
        
        # 计算价格变化
        changes = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        
        # 分离上涨和下跌
        gains = [max(change, 0) for change in changes]
        losses = [max(-change, 0) for change in changes]
        
        # 计算平均涨跌幅
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 100.0
        
        # 计算RSI
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def _calculate_macd(self, prices: List[float]) -> Dict:
        """
        计算MACD指标
        
        Args:
            prices: 价格列表
        
        Returns:
            MACD数据
        """
        if len(prices) < 26:
            return {"macd": 0, "signal": 0, "histogram": 0}
        
        # 计算EMA
        ema_12 = self._calculate_ema(prices, 12)
        ema_26 = self._calculate_ema(prices, 26)
        
        # MACD线
        macd = ema_12 - ema_26
        
        # 信号线（MACD的9日EMA）
        macd_values = []
        for i in range(26, len(prices)):
            ema_12_i = self._calculate_ema(prices[:i+1], 12)
            ema_26_i = self._calculate_ema(prices[:i+1], 26)
            macd_values.append(ema_12_i - ema_26_i)
        
        if len(macd_values) >= 9:
            signal = self._calculate_ema(macd_values, 9)
        else:
            signal = 0
        
        # 柱状图
        histogram = macd - signal
        
        return {
            "macd": macd,
            "signal": signal,
            "histogram": histogram
        }
    
    def _calculate_ema(self, prices: List[float], period: int) -> float:
        """
        计算指数移动平均线
        
        Args:
            prices: 价格列表
            period: 周期
        
        Returns:
            EMA值
        """
        if len(prices) < period:
            return sum(prices) / len(prices)
        
        multiplier = 2 / (period + 1)
        ema = sum(prices[:period]) / period
        
        for price in prices[period:]:
            ema = (price * multiplier) + (ema * (1 - multiplier))
        
        return ema