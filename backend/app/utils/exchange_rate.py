"""
汇率获取工具
支持获取实时汇率数据
"""
import requests
import json
from datetime import datetime, timedelta
from typing import Dict, Optional
from functools import lru_cache


class ExchangeRateClient:
    """汇率客户端"""
    
    def __init__(self):
        self.cache = {}
        self.cache_timeout = 3600  # 1小时缓存（汇率变化较慢）
    
    def get_usd_to_cny_rate(self) -> float:
        """
        获取美元兑人民币汇率
        
        Returns:
            USD/CNY 汇率
        """
        return self.get_rate("USD", "CNY")
    
    def get_rate(self, from_currency: str, to_currency: str) -> float:
        """
        获取两个货币之间的汇率
        
        Args:
            from_currency: 源货币代码（如 "USD"）
            to_currency: 目标货币代码（如 "CNY"）
        
        Returns:
            汇率
        """
        cache_key = f"{from_currency}_{to_currency}"
        
        # 检查缓存
        cached = self._get_cached(cache_key)
        if cached:
            return cached
        
        # 尝试多个数据源
        rate = self._get_rate_from_multiple_sources(from_currency, to_currency)
        
        if rate:
            self._set_cached(cache_key, rate)
            return rate
        
        # 返回默认汇率（仅作为后备）
        return 7.25  # 默认USD/CNY
    
    def _get_rate_from_multiple_sources(self, from_currency: str, to_currency: str) -> Optional[float]:
        """
        从多个数据源尝试获取汇率
        
        Args:
            from_currency: 源货币代码
            to_currency: 目标货币代码
        
        Returns:
            汇率，如果失败返回 None
        """
        sources = [
            self._get_from_exchangerate_api,
            self._get_from_fixer_api,
            self._get_from_openexchangerates,
        ]
        
        for source_func in sources:
            try:
                rate = source_func(from_currency, to_currency)
                if rate and rate > 0:
                    return rate
            except Exception as e:
                print(f"汇率数据源 {source_func.__name__} 失败: {e}")
                continue
        
        return None
    
    def _get_from_exchangerate_api(self, from_currency: str, to_currency: str) -> Optional[float]:
        """
        从 ExchangeRate-API 获取汇率
        
        Args:
            from_currency: 源货币代码
            to_currency: 目标货币代码
        
        Returns:
            汇率
        """
        try:
            url = f"https://api.exchangerate-api.com/v4/latest/{from_currency}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                rates = data.get("rates", {})
                rate = rates.get(to_currency)
                if rate:
                    return float(rate)
        except Exception as e:
            print(f"ExchangeRate-API 请求失败: {e}")
        
        return None
    
    def _get_from_fixer_api(self, from_currency: str, to_currency: str) -> Optional[float]:
        """
        从 Fixer API 获取汇率（免费版）
        
        Args:
            from_currency: 源货币代码
            to_currency: 目标货币代码
        
        Returns:
            汇率
        """
        try:
            # 使用免费端点
            url = f"https://api.fixer.io/latest?base={from_currency}&symbols={to_currency}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                rates = data.get("rates", {})
                rate = rates.get(to_currency)
                if rate:
                    return float(rate)
        except Exception as e:
            print(f"Fixer API 请求失败: {e}")
        
        return None
    
    def _get_from_openexchangerates(self, from_currency: str, to_currency: str) -> Optional[float]:
        """
        从 Open Exchange Rates 获取汇率（免费版）
        
        Args:
            from_currency: 源货币代码
            to_currency: 目标货币代码
        
        Returns:
            汇率
        """
        try:
            # 使用免费端点（需要APP_ID，这里使用公开的演示端点）
            url = f"https://open.er-api.com/v6/latest/{from_currency}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                rates = data.get("rates", {})
                rate = rates.get(to_currency)
                if rate:
                    return float(rate)
        except Exception as e:
            print(f"Open Exchange Rates 请求失败: {e}")
        
        return None
    
    def _get_cached(self, key: str) -> Optional[float]:
        """
        获取缓存的汇率
        
        Args:
            key: 缓存键
        
        Returns:
            缓存的汇率，如果过期返回 None
        """
        if key in self.cache:
            data, timestamp = self.cache[key]
            if datetime.now().timestamp() - timestamp < self.cache_timeout:
                return data
            else:
                del self.cache[key]
        return None
    
    def _set_cached(self, key: str, data: float):
        """
        设置缓存的汇率
        
        Args:
            key: 缓存键
            data: 汇率数据
        """
        self.cache[key] = (data, datetime.now().timestamp())
    
    @lru_cache(maxsize=10)
    def get_cached_rate(self, from_currency: str, to_currency: str) -> float:
        """
        获取带缓存的汇率（使用LRU缓存）
        
        Args:
            from_currency: 源货币代码
            to_currency: 目标货币代码
        
        Returns:
            汇率
        """
        return self.get_rate(from_currency, to_currency)


# 创建全局实例
exchange_rate_client = ExchangeRateClient()