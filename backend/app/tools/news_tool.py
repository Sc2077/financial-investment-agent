"""
新闻检索工具
"""
from langchain_core.tools import tool
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from app.models.news import News
from app.core.database import get_db
import json
from datetime import datetime, timedelta


@tool
def search_gold_news(keyword: str = "gold price", limit: int = 10) -> str:
    """
    搜索黄金相关新闻
    
    Args:
        keyword: 搜索关键词
        limit: 返回数量限制
    
    Returns:
        JSON格式新闻列表
    """
    try:
        # 这里使用数据库查询（在实际应用中可以从RAG向量数据库检索）
        # 目前返回模拟数据
        mock_news = [
            {
                "id": "1",
                "title": "黄金价格创近期新高，突破2000美元关口",
                "url": "https://example.com/news/1",
                "source": "Financial Times",
                "published_at": (datetime.now() - timedelta(hours=2)).isoformat(),
                "content": "黄金价格今日突破2000美元关口，创下近期新高。分析师认为受地缘政治不确定性影响，投资者避险情绪上升。",
                "sentiment": "positive"
            },
            {
                "id": "2",
                "title": "美联储加息预期升温，黄金承压下跌",
                "url": "https://example.com/news/2",
                "source": "Bloomberg",
                "published_at": (datetime.now() - timedelta(hours=5)).isoformat(),
                "content": "随着美联储加息预期升温，黄金价格承压下跌。市场关注即将公布的通胀数据。",
                "sentiment": "negative"
            },
            {
                "id": "3",
                "title": "全球央行持续增持黄金储备",
                "url": "https://example.com/news/3",
                "source": "Reuters",
                "published_at": (datetime.now() - timedelta(days=1)).isoformat(),
                "content": "多国央行持续增持黄金储备，显示出对黄金长期价值的信心。这一趋势可能支撑黄金价格。",
                "sentiment": "positive"
            }
        ]
        
        # 根据关键词过滤
        if keyword:
            keyword_lower = keyword.lower()
            mock_news = [
                news for news in mock_news
                if keyword_lower in news["title"].lower() or keyword_lower in news["content"].lower()
            ]
        
        return json.dumps(mock_news[:limit], ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"error": f"搜索新闻失败: {str(e)}"}, ensure_ascii=False)


@tool
def analyze_news_sentiment(news_text: str) -> str:
    """
    分析新闻情感倾向
    
    Args:
        news_text: 新闻文本
    
    Returns:
        JSON格式情感分析结果
    """
    try:
        # 简单的关键词分析（实际应用中应使用更复杂的NLP模型）
        positive_keywords = [
            "上涨", "突破", "新高", "支撑", "看好", "强劲", "积极", "增长",
            "rise", "breakthrough", "high", "support", "bullish", "strong", "positive", "growth"
        ]
        negative_keywords = [
            "下跌", "承压", "疲软", "看空", "担忧", "悲观", "下降",
            "fall", "pressure", "weak", "bearish", "concern", "negative", "decline"
        ]
        
        text_lower = news_text.lower()
        positive_count = sum(1 for kw in positive_keywords if kw in text_lower)
        negative_count = sum(1 for kw in negative_keywords if kw in text_lower)
        
        total = positive_count + negative_count
        
        if total == 0:
            sentiment = "neutral"
            confidence = 0.5
            explanation = "未检测到明显的情感倾向"
        elif positive_count > negative_count:
            sentiment = "positive"
            confidence = positive_count / total
            explanation = f"检测到{positive_count}个积极关键词，{negative_count}个消极关键词"
        else:
            sentiment = "negative"
            confidence = negative_count / total
            explanation = f"检测到{negative_count}个消极关键词，{positive_count}个积极关键词"
        
        result = {
            "sentiment": sentiment,
            "confidence": round(confidence, 2),
            "explanation": explanation,
            "positive_keywords_count": positive_count,
            "negative_keywords_count": negative_count
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"error": f"分析情感失败: {str(e)}"}, ensure_ascii=False)


@tool
def get_latest_news(limit: int = 10) -> str:
    """
    获取最新新闻
    
    Args:
        limit: 返回数量限制
    
    Returns:
        JSON格式最新新闻列表
    """
    return search_gold_news(limit=limit)


@tool
def analyze_news_impact(news_ids: list = None) -> str:
    """
    分析新闻对市场的影响
    
    Args:
        news_ids: 新闻ID列表（可选）
    
    Returns:
        JSON格式新闻影响分析结果
    """
    try:
        # 获取新闻
        if news_ids:
            # 根据ID获取新闻
            all_news = json.loads(search_gold_news(limit=100))
            selected_news = [news for news in all_news if news["id"] in news_ids]
        else:
            # 获取最新新闻
            selected_news = json.loads(search_gold_news(limit=5))
        
        if not selected_news:
            return json.dumps({"error": "未找到相关新闻"}, ensure_ascii=False)
        
        # 分析每条新闻的情感
        sentiment_results = []
        positive_count = 0
        negative_count = 0
        neutral_count = 0
        
        for news in selected_news:
            sentiment_data = json.loads(analyze_news_sentiment(news["content"]))
            sentiment_results.append({
                "news_id": news["id"],
                "title": news["title"],
                "sentiment": sentiment_data["sentiment"],
                "confidence": sentiment_data["confidence"]
            })
            
            if sentiment_data["sentiment"] == "positive":
                positive_count += 1
            elif sentiment_data["sentiment"] == "negative":
                negative_count += 1
            else:
                neutral_count += 1
        
        # 综合判断市场影响
        total = len(selected_news)
        if positive_count > negative_count:
            overall_sentiment = "positive"
            impact = "positive"
            overall_description = "整体来看，新闻情绪偏积极，可能对黄金价格产生正面影响"
        elif negative_count > positive_count:
            overall_sentiment = "negative"
            impact = "negative"
            overall_description = "整体来看，新闻情绪偏消极，可能对黄金价格产生负面影响"
        else:
            overall_sentiment = "neutral"
            impact = "neutral"
            overall_description = "整体来看，新闻情绪中性，对黄金价格影响有限"
        
        result = {
            "overall_sentiment": overall_sentiment,
            "impact": impact,
            "overall_description": overall_description,
            "positive_count": positive_count,
            "negative_count": negative_count,
            "neutral_count": neutral_count,
            "total_news": total,
            "sentiment_distribution": {
                "positive": round(positive_count / total * 100, 2) if total > 0 else 0,
                "negative": round(negative_count / total * 100, 2) if total > 0 else 0,
                "neutral": round(neutral_count / total * 100, 2) if total > 0 else 0
            },
            "news_analysis": sentiment_results
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"error": f"分析新闻影响失败: {str(e)}"}, ensure_ascii=False)