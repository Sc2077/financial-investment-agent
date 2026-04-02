"""
价格历史模型
"""
from sqlalchemy import Column, String, Date, Numeric, BigInteger, Index
from app.core.database import Base


class PriceHistory(Base):
    """
    价格历史模型
    """
    __tablename__ = "price_history"

    id = Column(String(36), primary_key=True, index=True, comment="主键ID")
    symbol = Column(String(20), nullable=False, comment="交易品种代码")
    date = Column(Date, nullable=False, comment="日期")
    open_price = Column(Numeric(10, 2), comment="开盘价")
    high_price = Column(Numeric(10, 2), comment="最高价")
    low_price = Column(Numeric(10, 2), comment="最低价")
    close_price = Column(Numeric(10, 2), comment="收盘价")
    volume = Column(BigInteger, comment="成交量")
    created_at = Column(String(50), nullable=False, comment="创建时间")

    # 索引
    __table_args__ = (
        Index('idx_price_history_symbol_date', 'symbol', 'date'),
    )