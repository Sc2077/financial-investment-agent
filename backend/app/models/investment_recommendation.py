"""
投资建议模型
"""
from sqlalchemy import Column, String, ForeignKey, Text, Numeric
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class InvestmentRecommendation(BaseModel):
    """
    投资建议模型
    """
    __tablename__ = "investment_recommendations"

    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, comment="用户ID")
    symbol = Column(String(20), nullable=False, comment="交易品种代码")
    recommendation_type = Column(String(20), nullable=False, comment="建议类型(buy/sell/hold)")
    target_price = Column(Numeric(10, 2), comment="目标价格")
    risk_level = Column(String(20), comment="风险等级(low/medium/high)")
    reason = Column(Text, comment="建议理由")

    # 关系
    user = relationship("User", back_populates="recommendations")