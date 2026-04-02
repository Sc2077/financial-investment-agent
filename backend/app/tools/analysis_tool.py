"""
投资分析工具
"""
from langchain_core.tools import tool
from app.utils.yfinance_client import yfinance_client
import json


@tool
def calculate_technical_indicators(symbol: str = "GC=F", period: str = "1y") -> str:
    """
    计算技术指标
    
    Args:
        symbol: 交易品种代码
        period: 时间周期
    
    Returns:
        JSON格式技术指标数据，包括移动平均线（MA）、相对强弱指标（RSI）、MACD等
    """
    try:
        data = yfinance_client.get_historical_data(symbol, period)
        
        if len(data) < 20:
            return json.dumps({"error": "数据不足，无法计算技术指标"}, ensure_ascii=False)
        
        closes = [float(item["close"]) for item in data]
        
        # 计算移动平均线
        ma_5 = sum(closes[-5:]) / 5
        ma_10 = sum(closes[-10:]) / 10
        ma_20 = sum(closes[-20:]) / 20
        ma_50 = sum(closes[-50:]) / 50 if len(closes) >= 50 else None
        
        # 计算RSI
        rsi = _calculate_rsi(closes)
        
        # 计算MACD
        macd_data = _calculate_macd(closes)
        
        result = {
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
        
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"error": f"计算技术指标失败: {str(e)}"}, ensure_ascii=False)


@tool
def analyze_market_trend(symbol: str = "GC=F", period: str = "1y") -> str:
    """
    分析市场趋势
    
    Args:
        symbol: 交易品种代码
        period: 时间周期
    
    Returns:
        JSON格式趋势分析结果
    """
    try:
        data = yfinance_client.get_historical_data(symbol, period)
        
        if len(data) < 10:
            return json.dumps({"error": "数据不足，无法分析趋势"}, ensure_ascii=False)
        
        closes = [float(item["close"]) for item in data]
        
        # 计算短期和长期趋势
        short_trend = (closes[-1] - closes[-5]) / closes[-5] * 100 if len(closes) >= 5 else 0
        long_trend = (closes[-1] - closes[-20]) / closes[-20] * 100 if len(closes) >= 20 else 0
        
        # 判断趋势
        if short_trend > 0 and long_trend > 0:
            trend = "bullish"
            trend_desc = "上升趋势"
        elif short_trend < 0 and long_trend < 0:
            trend = "bearish"
            trend_desc = "下降趋势"
        else:
            trend = "neutral"
            trend_desc = "震荡趋势"
        
        # 计算支撑位和阻力位
        highs = [float(item["high"]) for item in data]
        lows = [float(item["low"]) for item in data]
        
        support_level = min(lows[-20:]) if len(lows) >= 20 else min(lows)
        resistance_level = max(highs[-20:]) if len(highs) >= 20 else max(highs)
        
        result = {
            "trend": trend,
            "trend_description": trend_desc,
            "short_term_change": round(short_trend, 2),
            "long_term_change": round(long_trend, 2),
            "support_level": round(support_level, 2),
            "resistance_level": round(resistance_level, 2),
            "current_price": closes[-1],
            "analysis": f"当前价格{closes[-1]:.2f}，处于{trend_desc}。支撑位在{support_level:.2f}，阻力位在{resistance_level:.2f}。"
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"error": f"分析趋势失败: {str(e)}"}, ensure_ascii=False)


@tool
def generate_investment_recommendation(
    symbol: str = "GC=F",
    risk_level: str = "moderate"
) -> str:
    """
    生成投资建议
    
    Args:
        symbol: 交易品种代码
        risk_level: 风险偏好（conservative, moderate, aggressive）
    
    Returns:
        JSON格式投资建议
    """
    try:
        trend_data = json.loads(analyze_market_trend(symbol))
        
        if "error" in trend_data:
            return json.dumps(trend_data, ensure_ascii=False)
        
        indicators_data = json.loads(calculate_technical_indicators(symbol))
        
        # 基于风险级别和技术指标生成建议
        rsi = indicators_data.get("rsi", 50)
        trend = trend_data.get("trend", "neutral")
        current_price = trend_data.get("current_price", 0)
        
        # 基于RSI判断超买超卖
        if rsi > 70:
            rsi_signal = "sell"
            rsi_reason = "RSI超过70，表明可能超买"
        elif rsi < 30:
            rsi_signal = "buy"
            rsi_reason = "RSI低于30，表明可能超卖"
        else:
            rsi_signal = "hold"
            rsi_reason = "RSI处于中性区域"
        
        # 综合判断
        if trend == "bullish" and risk_level in ["moderate", "aggressive"]:
            recommendation = "buy"
            confidence = 0.75
        elif trend == "bearish" and risk_level in ["conservative", "moderate"]:
            recommendation = "sell"
            confidence = 0.7
        else:
            recommendation = "hold"
            confidence = 0.6
        
        # 调整基于RSI
        if rsi_signal == "buy" and recommendation != "sell":
            recommendation = "buy"
            confidence = min(confidence + 0.1, 0.9)
        elif rsi_signal == "sell" and recommendation != "buy":
            recommendation = "sell"
            confidence = min(confidence + 0.1, 0.9)
        
        # 计算目标价位
        if recommendation == "buy":
            target_price = current_price * 1.05
        elif recommendation == "sell":
            target_price = current_price * 0.95
        else:
            target_price = current_price
        
        result = {
            "symbol": symbol,
            "recommendation": recommendation,
            "target_price": round(target_price, 2),
            "risk_level": risk_level,
            "confidence": round(confidence, 2),
            "reason": f"{trend_data.get('analysis', '')}。{rsi_reason}。基于{risk_level}风险偏好，建议{recommendation}。",
            "current_price": current_price,
            "rsi": rsi,
            "trend": trend
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"error": f"生成投资建议失败: {str(e)}"}, ensure_ascii=False)


def _calculate_rsi(prices: list, period: int = 14) -> float:
    """计算RSI指标"""
    if len(prices) < period + 1:
        return 50.0
    
    changes = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    gains = [max(change, 0) for change in changes]
    losses = [max(-change, 0) for change in changes]
    
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    
    if avg_loss == 0:
        return 100.0
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi


def _calculate_macd(prices: list) -> dict:
    """计算MACD指标"""
    if len(prices) < 26:
        return {"macd": 0, "signal": 0, "histogram": 0}
    
    ema_12 = _calculate_ema(prices, 12)
    ema_26 = _calculate_ema(prices, 26)
    macd = ema_12 - ema_26
    
    macd_values = []
    for i in range(26, len(prices)):
        ema_12_i = _calculate_ema(prices[:i+1], 12)
        ema_26_i = _calculate_ema(prices[:i+1], 26)
        macd_values.append(ema_12_i - ema_26_i)
    
    if len(macd_values) >= 9:
        signal = _calculate_ema(macd_values, 9)
    else:
        signal = 0
    
    histogram = macd - signal
    
    return {
        "macd": macd,
        "signal": signal,
        "histogram": histogram
    }


def _calculate_ema(prices: list, period: int) -> float:
    """计算指数移动平均线"""
    if len(prices) < period:
        return sum(prices) / len(prices)
    
    multiplier = 2 / (period + 1)
    ema = sum(prices[:period]) / period
    
    for price in prices[period:]:
        ema = (price * multiplier) + (ema * (1 - multiplier))
    
    return ema