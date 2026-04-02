"""
LangChain工具模块
"""
from app.tools.price_tool import get_current_gold_price
from app.tools.history_tool import get_gold_price_history, get_price_statistics
from app.tools.analysis_tool import (
    calculate_technical_indicators,
    analyze_market_trend,
    generate_investment_recommendation
)
from app.tools.news_tool import (
    search_gold_news,
    analyze_news_sentiment,
    get_latest_news,
    analyze_news_impact
)

# 所有工具列表
ALL_TOOLS = [
    get_current_gold_price,
    get_gold_price_history,
    get_price_statistics,
    calculate_technical_indicators,
    analyze_market_trend,
    generate_investment_recommendation,
    search_gold_news,
    analyze_news_sentiment,
    get_latest_news,
    analyze_news_impact
]

__all__ = [
    "ALL_TOOLS",
    "get_current_gold_price",
    "get_gold_price_history",
    "get_price_statistics",
    "calculate_technical_indicators",
    "analyze_market_trend",
    "generate_investment_recommendation",
    "search_gold_news",
    "analyze_news_sentiment",
    "get_latest_news",
    "analyze_news_impact"
]