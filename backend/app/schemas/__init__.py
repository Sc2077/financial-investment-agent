"""
Pydantic schemas模块
"""
from app.schemas.user import (
    UserBase,
    UserCreate,
    UserLogin,
    UserResponse,
    Token,
    TokenData,
)
from app.schemas.conversation import (
    ConversationBase,
    ConversationCreate,
    ConversationResponse,
    MessageBase,
    MessageCreate,
    MessageResponse,
    ChatRequest,
)
from app.schemas.gold_price import (
    GoldPrice,
    PriceHistory,
    SymbolInfo,
    TechnicalIndicators,
    MarketAnalysis,
)
from app.schemas.investment import (
    InvestmentRecommendationCreate,
    InvestmentRecommendationResponse,
    InvestmentRecommendation,
    MarketAnalyzeRequest,
    RecommendationRequest,
)
from app.schemas.news import (
    News,
    NewsAnalysis,
    NewsSearchRequest,
)

__all__ = [
    "UserBase",
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "Token",
    "TokenData",
    "ConversationBase",
    "ConversationCreate",
    "ConversationResponse",
    "MessageBase",
    "MessageCreate",
    "MessageResponse",
    "ChatRequest",
    "GoldPrice",
    "PriceHistory",
    "SymbolInfo",
    "TechnicalIndicators",
    "MarketAnalysis",
    "InvestmentRecommendationCreate",
    "InvestmentRecommendationResponse",
    "InvestmentRecommendation",
    "MarketAnalyzeRequest",
    "RecommendationRequest",
    "News",
    "NewsAnalysis",
    "NewsSearchRequest",
]