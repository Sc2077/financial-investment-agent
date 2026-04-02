"""
历史数据工具
"""
from langchain_core.tools import tool
from app.utils.yfinance_client import yfinance_client
import json


@tool
def get_gold_price_history(symbol: str = "GC=F", period: str = "1y") -> str:
    """
    获取黄金历史价格数据
    
    Args:
        symbol: 交易品种代码
        period: 时间周期（1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max）
    
    Returns:
        JSON格式历史价格数据，包括日期、开盘价、最高价、最低价、收盘价、成交量
    """
    try:
        data = yfinance_client.get_historical_data(symbol, period)
        
        # 转换Decimal为float
        result = []
        for item in data:
            result.append({
                "date": item["date"],
                "open": float(item["open"]),
                "high": float(item["high"]),
                "low": float(item["low"]),
                "close": float(item["close"]),
                "volume": item["volume"]
            })
        
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"error": f"获取历史数据失败: {str(e)}"}, ensure_ascii=False)


@tool
def get_price_statistics(symbol: str = "GC=F") -> str:
    """
    获取价格统计数据
    
    Args:
        symbol: 交易品种代码
    
    Returns:
        JSON格式统计数据，包括最高价、最低价、平均价、波动率等
    """
    try:
        stats = yfinance_client.get_price_statistics(symbol)
        
        # 转换Decimal为float
        result = {
            "symbol": stats["symbol"],
            "period": stats["period"],
            "highest": float(stats["highest"]) if stats.get("highest") else None,
            "lowest": float(stats["lowest"]) if stats.get("lowest") else None,
            "average": float(stats["average"]) if stats.get("average") else None,
            "current": float(stats["current"]) if stats.get("current") else None,
            "change": float(stats["change"]) if stats.get("change") else None,
            "change_percent": float(stats["change_percent"]) if stats.get("change_percent") else None,
            "volatility": float(stats["volatility"]) if stats.get("volatility") else None,
            "data_points": stats.get("data_points", 0)
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"error": f"获取统计数据失败: {str(e)}"}, ensure_ascii=False)