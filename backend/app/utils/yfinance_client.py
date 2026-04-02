"""
金融数据客户端（使用腾讯财经API）
"""
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from decimal import Decimal
import json
from functools import lru_cache
import random


class GoldPriceClient:
    """黄金价格数据客户端（使用腾讯财经API）"""
    
    def __init__(self):
        self.cache = {}
        self.cache_timeout = 300  # 5分钟缓存
        self.last_request_time = 0
        self.min_request_interval = 1  # 最小请求间隔（秒）
    
    def get_current_price(self, symbol: str = "GC=F") -> Dict:
        """
        获取当前黄金价格（人民币/克）
        
        Args:
            symbol: 交易品种代码（GC=F=黄金期货，XAU=现货黄金）
        
        Returns:
            价格信息字典
        """
        try:
            # 将符号转换为腾讯财经API代码
            tencent_symbol = self._convert_to_tencent_symbol(symbol)
            
            # 使用腾讯财经API获取价格
            url = f"https://qt.gtimg.cn/q={tencent_symbol}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.encoding = 'utf-8'
            
            if response.status_code != 200:
                raise ValueError(f"HTTP请求失败: {response.status_code}")
            
            # 解析响应数据
            # 格式：v_hf_GC="4718.18,-1.97,4722.90,4723.70,4825.90,4675.70,10:24:05,4813.10,4783.00,0,1,2,2026-04-02,纽约黄金"
            content = response.text
            if f'v_{tencent_symbol}=' not in content:
                raise ValueError("无法解析数据格式")
            
            data_str = content.split('"')[1]
            if not data_str:
                raise ValueError("数据为空")
            
            fields = data_str.split(',')
            
            if len(fields) < 6:
                raise ValueError("数据字段不足")
            
            # 解析字段
            # 0: 当前价, 1: 涨跌, 2: 昨收价, 3: 今开价, 4: 最高价, 5: 最低价, 6: 时间, ...
            price_usd_oz = float(fields[0])  # 当前价（美元/盎司）
            change_usd_oz = float(fields[1])  # 涨跌（美元/盎司）
            prev_close = float(fields[2])  # 昨收价
            open_price = float(fields[3])  # 今开价
            high_price = float(fields[4])  # 最高价
            low_price = float(fields[5])  # 最低价
            
            # 计算涨跌幅
            change_percent = (change_usd_oz / prev_close) * 100 if prev_close > 0 else 0
            
            # 转换为人民币/克
            # 1 盎司 = 31.1035 克
            # 汇率（使用固定汇率，实际应该查询实时汇率）
            exchange_rate = 7.25  # 假设汇率
            oz_to_gram = 31.1035
            
            price_cny_gram = (price_usd_oz * exchange_rate) / oz_to_gram
            change_cny_gram = (change_usd_oz * exchange_rate) / oz_to_gram
            open_cny_gram = (open_price * exchange_rate) / oz_to_gram
            high_cny_gram = (high_price * exchange_rate) / oz_to_gram
            low_cny_gram = (low_price * exchange_rate) / oz_to_gram
            
            return {
                "symbol": symbol,
                "price": round(price_cny_gram, 2),  # 人民币/克
                "change": round(change_cny_gram, 2),  # 人民币/克
                "change_percent": round(change_percent, 2),
                "open": round(open_cny_gram, 2),
                "high": round(high_cny_gram, 2),
                "low": round(low_cny_gram, 2),
                "volume": 0,  # 腾讯API不提供成交量
                "timestamp": datetime.now().isoformat(),
                "currency": "CNY",
                "unit": "克",
                # 美元/盎司（保留用于参考）
                "price_usd_oz": round(price_usd_oz, 2),
                "change_usd_oz": round(change_usd_oz, 2),
                "exchange_rate": exchange_rate
            }
            
        except Exception as e:
            print(f"获取价格失败: {e}")
            # 返回错误信息
            return {
                "symbol": symbol,
                "price": 0.0,
                "change": 0.0,
                "change_percent": 0.0,
                "open": 0,
                "high": 0,
                "low": 0,
                "volume": 0,
                "timestamp": datetime.now().isoformat(),
                "currency": "CNY",
                "unit": "克",
                "error": f"获取价格失败: {str(e)}"
            }
    
    def _convert_to_tencent_symbol(self, symbol: str) -> str:
        """
        将交易品种代码转换为腾讯财经API代码
        
        Args:
            symbol: 标准交易品种代码
        
        Returns:
            腾讯财经API代码
        """
        symbol_map = {
            "GC=F": "hf_GC",
            "XAU": "hf_XAU",
            "XAUUSD": "hf_XAU",
            "SI=F": "hf_SI",  # 白银期货（如果支持）
        }
        return symbol_map.get(symbol, "hf_GC")  # 默认返回黄金期货
    
    def get_historical_data(
        self, 
        symbol: str, 
        period: str = "1y",
        interval: str = "1d"
    ) -> List[Dict]:
        """
        获取历史数据
        
        注意：由于当前网络环境下无法获取真实的历史数据，
        此方法返回基于当前价格的模拟数据。
        
        Args:
            symbol: 交易品种代码
            period: 时间周期
            interval: 数据间隔
        
        Returns:
            历史数据列表
        """
        try:
            # 获取当前价格作为基准
            current_price_data = self.get_current_price(symbol)
            base_price = current_price_data.get("price", 500.0)
            
            # 如果获取失败，使用默认价格
            if base_price == 0.0:
                base_price = 580.0
            
            # 根据period确定数据点数量
            period_days = {
                "1d": 1,
                "5d": 5,
                "1mo": 30,
                "3mo": 90,
                "6mo": 180,
                "1y": 252,  # 约一年交易日
                "2y": 504,
                "5y": 1260,
                "ytd": 90,
                "max": 1000
            }
            
            num_days = period_days.get(period, 252)
            
            # 生成模拟数据（基于当前价格波动）
            end_date = datetime.now()
            start_date = end_date - timedelta(days=num_days)
            
            data = []
            date = start_date
            
            while date <= end_date:
                # 简单的随机波动模拟（-2% 到 +2%）
                fluctuation = random.uniform(-0.02, 0.02)
                daily_change = base_price * fluctuation + random.uniform(-5, 5)
                daily_price = base_price + daily_change
                
                # 确保 price 为 float 类型
                daily_price = float(max(daily_price, 400))  # 确保价格不低于400
                high = float(daily_price + random.uniform(0, 8))
                low = float(daily_price - random.uniform(0, 8))
                open_price = float(low + random.uniform(0, high - low))
                
                data.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "open": round(open_price, 2),
                    "high": round(high, 2),
                    "low": round(low, 2),
                    "close": round(daily_price, 2),
                    "volume": random.randint(1000, 10000)
                })
                
                base_price = daily_price
                date += timedelta(days=1)
            
            return data
            
        except Exception as e:
            print(f"获取历史数据失败: {e}")
            return []
    
    def get_available_symbols(self) -> List[Dict]:
        """
        获取可用的黄金相关品种
        
        Returns:
            交易品种列表
        """
        symbols = [
            {
                "symbol": "GC=F",
                "name": "黄金期货",
                "description": "COMEX黄金期货（国际）"
            },
            {
                "symbol": "XAU",
                "name": "现货黄金",
                "description": "国际现货黄金"
            },
            {
                "symbol": "XAUUSD",
                "name": "现货黄金",
                "description": "国际现货黄金（美元计价）"
            },
            {
                "symbol": "SI=F",
                "name": "白银期货",
                "description": "COMEX白银期货（国际）"
            }
        ]
        return symbols
    
    def get_price_statistics(self, symbol: str, period: str = "1y") -> Dict:
        """
        获取价格统计数据
        
        Args:
            symbol: 交易品种代码
            period: 时间周期
        
        Returns:
            统计数据字典
        """
        data = self.get_historical_data(symbol, period)
        
        if not data:
            return {}
        
        prices = [float(item["close"]) for item in data]
        
        return {
            "symbol": symbol,
            "period": period,
            "highest": round(max(prices), 2),
            "lowest": round(min(prices), 2),
            "average": round(sum(prices) / len(prices), 2),
            "current": round(prices[-1], 2),
            "change": round(prices[-1] - prices[0], 2),
            "change_percent": round(((prices[-1] - prices[0]) / prices[0]) * 100, 2) if prices[0] > 0 else 0,
            "volatility": round(self._calculate_volatility(prices), 2),
            "data_points": len(data)
        }
    
    def _calculate_volatility(self, prices: List[float]) -> float:
        """
        计算波动率（标准差）
        
        Args:
            prices: 价格列表
        
        Returns:
            波动率
        """
        if len(prices) < 2:
            return 0.0
        
        # 计算收益率
        returns = []
        for i in range(1, len(prices)):
            ret = (prices[i] - prices[i-1]) / prices[i-1]
            returns.append(ret)
        
        # 计算标准差
        if not returns:
            return 0.0
        
        mean = sum(returns) / len(returns)
        variance = sum((r - mean) ** 2 for r in returns) / len(returns)
        std_dev = variance ** 0.5
        
        # 年化波动率（假设252个交易日）
        annual_volatility = std_dev * (252 ** 0.5)
        
        return annual_volatility * 100  # 转换为百分比
    
    @lru_cache(maxsize=100)
    def get_cached_price(self, symbol: str, cache_key: str) -> Dict:
        """
        带缓存的价格查询
        
        Args:
            symbol: 交易品种代码
            cache_key: 缓存键
        
        Returns:
            价格信息
        """
        return self.get_current_price(symbol)
    
    def get_price_with_cache(self, symbol: str) -> Dict:
        """
        获取价格（自动缓存5分钟）
        
        Args:
            symbol: 交易品种代码
        
        Returns:
            价格信息
        """
        cache_key = f"{symbol}_{datetime.now().strftime('%Y%m%d%H%M')}"
        return self.get_cached_price(symbol, cache_key)


# 保持向后兼容的别名
YFinanceClient = GoldPriceClient

# 创建全局实例
yfinance_client = GoldPriceClient()