"""
价格查询工具
"""
from langchain_core.tools import tool
from app.utils.yfinance_client import yfinance_client
from app.core.config import settings
from decimal import Decimal
import json


@tool
def get_current_gold_price(symbol: str = "GC=F") -> str:
    """
    获取黄金当前价格（人民币/克）
    
    Args:
        symbol: 交易品种代码，默认为GC=F（黄金期货）
    
    Returns:
        JSON格式价格信息，包括当前价格、涨跌幅等（单位：人民币/克）
        数据源根据配置自动选择（腾讯财经或 MCP）
    """
    try:
        # 根据配置选择数据源
        price_source = settings.GOLD_PRICE_SOURCE
        price_data = yfinance_client.get_current_price(symbol)
        
        if "error" in price_data:
            return json.dumps(price_data, ensure_ascii=False, indent=2)
        
        # 返回人民币/克价格
        result = {
            "symbol": price_data["symbol"],
            "price": price_data["price"],  # 人民币/克
            "change": price_data["change"],  # 人民币/克
            "change_percent": price_data["change_percent"],
            "unit": "克",
            "currency": "人民币",
            "price_usd_oz": price_data.get("price_usd_oz"),  # 美元/盎司
            "change_usd_oz": price_data.get("change_usd_oz"),  # 美元/盎司
            "timestamp": price_data["timestamp"],
            "data_source": price_source,  # 数据源信息
            "note": f"数据来源: {'腾讯财经API' if price_source == 'tencent' else 'Asset Price MCP 服务器'}"
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({
            "error": f"获取价格失败: {str(e)}",
            "data_source": settings.GOLD_PRICE_SOURCE
        }, ensure_ascii=False)