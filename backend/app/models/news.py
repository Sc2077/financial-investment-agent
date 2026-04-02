"""
新闻模型
"""
from sqlalchemy import Column, String, Text, DateTime
from app.models.base import BaseModel


class News(BaseModel):
    """
    新闻模型
    """
    __tablename__ = "news"

    title = Column(String(500), nullable=False, comment="新闻标题")
    url = Column(String(1000), comment="新闻链接")
    source = Column(String(100), comment="新闻来源")
    published_at = Column(DateTime, comment="发布时间")
    content = Column(Text, comment="新闻内容")
    sentiment = Column(String(20), comment="情感倾向(positive/negative/neutral)")