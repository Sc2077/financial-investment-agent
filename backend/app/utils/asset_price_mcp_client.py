"""
Asset Price MCP 客户端
用于与 asset-price-mcp MCP 服务器通信，获取黄金等资产价格
"""
import asyncio
import json
import subprocess
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid


class AssetPriceMCPClient:
    """Asset Price MCP 客户端类"""
    
    def __init__(self, server_command: List[str] = None):
        """
        初始化 MCP 客户端
        
        Args:
            server_command: 启动 MCP 服务器的命令列表
                           默认: ["npx", "-y", "asset-price-mcp"]
        """
        self.server_command = server_command or ["npx", "-y", "asset-price-mcp"]
        self.process = None
        self.request_id = 0
        self.initialized = False
        self.cache = {}
        self.cache_timeout = 300  # 5分钟缓存
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self.stop()
    
    async def start(self):
        """启动 MCP 服务器"""
        try:
            # 启动 asset-price-mcp 服务器
            self.process = await asyncio.create_subprocess_exec(
                *self.server_command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # 等待服务器启动
            await asyncio.sleep(2)
            
            # 初始化会话
            await self._initialize()
            
        except Exception as e:
            print(f"启动 MCP 服务器失败: {e}")
            raise
    
    async def stop(self):
        """停止 MCP 服务器"""
        if self.process:
            self.process.terminate()
            await self.process.wait()
            self.process = None
        self.initialized = False
    
    async def _initialize(self):
        """初始化 MCP 会话"""
        try:
            # 发送初始化请求
            response = await self._send_request({
                "jsonrpc": "2.0",
                "id": self._next_id(),
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {
                        "name": "financial-investment-agent",
                        "version": "1.0.0"
                    }
                }
            })
            
            if response and "result" in response:
                # 发送 initialized 通知
                await self._send_notification({
                    "jsonrpc": "2.0",
                    "method": "notifications/initialized"
                })
                self.initialized = True
                print("MCP 客户端初始化成功")
            else:
                raise Exception("MCP 初始化响应无效")
                
        except Exception as e:
            print(f"MCP 初始化失败: {e}")
            raise
    
    async def _send_request(self, request: Dict) -> Optional[Dict]:
        """
        发送 JSON-RPC 请求并等待响应
        
        Args:
            request: JSON-RPC 请求对象
        
        Returns:
            响应对象
        """
        if not self.process or not self.process.stdin:
            raise Exception("MCP 服务器未运行")
        
        try:
            # 发送请求
            request_json = json.dumps(request) + "\n"
            self.process.stdin.write(request_json)
            await self.process.stdin.drain()
            
            # 读取响应
            response_line = await self.process.stdout.readline()
            if not response_line:
                raise Exception("无法读取 MCP 响应")
            
            response = json.loads(response_line.strip())
            return response
            
        except Exception as e:
            print(f"发送 MCP 请求失败: {e}")
            return None
    
    async def _send_notification(self, notification: Dict):
        """
        发送 JSON-RPC 通知（不等待响应）
        
        Args:
            notification: JSON-RPC 通知对象
        """
        if not self.process or not self.process.stdin:
            raise Exception("MCP 服务器未运行")
        
        try:
            notification_json = json.dumps(notification) + "\n"
            self.process.stdin.write(notification_json)
            await self.process.stdin.drain()
            
        except Exception as e:
            print(f"发送 MCP 通知失败: {e}")
    
    def _next_id(self) -> int:
        """生成下一个请求 ID"""
        self.request_id += 1
        return self.request_id
    
    async def _call_tool(self, tool_name: str, arguments: Dict = None) -> Any:
        """
        调用 MCP 工具
        
        Args:
            tool_name: 工具名称
            arguments: 工具参数
        
        Returns:
            工具执行结果
        """
        if not self.initialized:
            raise Exception("MCP 客户端未初始化")
        
        try:
            response = await self._send_request({
                "jsonrpc": "2.0",
                "id": self._next_id(),
                "method": "tools/call",
                "params": {
                    "name": tool_name,
                    "arguments": arguments or {}
                }
            })
            
            if response and "result" in response:
                return response["result"]
            else:
                raise Exception(f"工具调用失败: {response}")
                
        except Exception as e:
            print(f"调用 MCP 工具失败: {e}")
            return None
    
    async def list_assets(self) -> List[Dict]:
        """
        列出所有支持的资产
        
        Returns:
            资产列表
        """
        cache_key = "assets_list"
        cached = self._get_cached(cache_key)
        if cached:
            return cached
        
        result = await self._call_tool("list_assets", {})
        
        if result and "content" in result:
            # 解析结果
            assets = self._parse_assets_result(result["content"])
            self._set_cached(cache_key, assets)
            return assets
        
        return []
    
    def _parse_assets_result(self, content: List[Dict]) -> List[Dict]:
        """
        解析资产列表结果
        
        Args:
            content: 内容列表
        
        Returns:
            资产列表
        """
        assets = []
        for item in content:
            if item.get("type") == "text":
                text = item.get("text", "")
                # 解析文本格式的资产列表
                lines = text.split("\n")
                for line in lines:
                    if ":" in line:
                        name, symbol = line.split(":", 1)
                        assets.append({
                            "name": name.strip(),
                            "symbol": symbol.strip()
                        })
        return assets
    
    async def get_asset_price(self, symbol: str = "XAU", currency: str = "USD") -> Dict:
        """
        获取资产价格
        
        Args:
            symbol: 资产符号（如 "XAU" 表示黄金）
            currency: 货币单位（默认 "USD"）
        
        Returns:
            价格信息
        """
        cache_key = f"price_{symbol}_{currency}"
        cached = self._get_cached(cache_key)
        if cached:
            return cached
        
        result = await self._call_tool("get_asset_price", {
            "symbol": symbol,
            "currency": currency
        })
        
        if result and "content" in result:
            price_info = self._parse_price_result(result["content"], symbol)
            self._set_cached(cache_key, price_info)
            return price_info
        
        return {
            "symbol": symbol,
            "price": 0,
            "error": "无法获取价格"
        }
    
    def _parse_price_result(self, content: List[Dict], symbol: str) -> Dict:
        """
        解析价格结果
        
        Args:
            content: 内容列表
            symbol: 资产符号
        
        Returns:
            价格信息
        """
        price_info = {
            "symbol": symbol,
            "price": 0,
            "timestamp": datetime.now().isoformat()
        }
        
        for item in content:
            if item.get("type") == "text":
                text = item.get("text", "")
                # 解析文本格式的价格信息
                # 格式可能是: "Gold (XAU): 2345.67 USD"
                if ":" in text:
                    try:
                        parts = text.split(":")
                        if len(parts) >= 2:
                            value_str = parts[1].strip().split()[0]
                            price_info["price"] = float(value_str)
                    except (ValueError, IndexError):
                        pass
        
        return price_info
    
    def _get_cached(self, key: str) -> Optional[Any]:
        """
        获取缓存数据
        
        Args:
            key: 缓存键
        
        Returns:
            缓存的数据，如果过期则返回 None
        """
        if key in self.cache:
            data, timestamp = self.cache[key]
            if datetime.now().timestamp() - timestamp < self.cache_timeout:
                return data
            else:
                del self.cache[key]
        return None
    
    def _set_cached(self, key: str, data: Any):
        """
        设置缓存数据
        
        Args:
            key: 缓存键
            data: 要缓存的数据
        """
        self.cache[key] = (data, datetime.now().timestamp())
    
    async def get_current_price(self, symbol: str = "XAU") -> Dict:
        """
        获取当前价格（兼容现有接口）
        
        Args:
            symbol: 交易品种代码
        
        Returns:
            价格信息字典
        """
        try:
            # 获取美元价格
            price_info = await self.get_asset_price(symbol, "USD")
            
            if "error" in price_info:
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
                    "currency": "USD",
                    "unit": "盎司",
                    "error": price_info.get("error")
                }
            
            # 转换为人民币/克
            price_usd_oz = price_info.get("price", 0)
            
            # 汇率（使用固定汇率，实际应该查询实时汇率）
            exchange_rate = 7.25
            oz_to_gram = 31.1035
            
            price_cny_gram = (price_usd_oz * exchange_rate) / oz_to_gram
            
            return {
                "symbol": symbol,
                "price": round(price_cny_gram, 2),
                "change": 0.0,  # MCP 可能不提供涨跌信息
                "change_percent": 0.0,
                "open": round(price_cny_gram, 2),
                "high": round(price_cny_gram, 2),
                "low": round(price_cny_gram, 2),
                "volume": 0,
                "timestamp": datetime.now().isoformat(),
                "currency": "CNY",
                "unit": "克",
                "price_usd_oz": round(price_usd_oz, 2),
                "exchange_rate": exchange_rate
            }
            
        except Exception as e:
            print(f"获取价格失败: {e}")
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
    
    async def get_available_symbols(self) -> List[Dict]:
        """
        获取可用的交易品种（兼容现有接口）
        
        Returns:
            交易品种列表
        """
        assets = await self.list_assets()
        
        # 转换为标准格式
        symbols = []
        for asset in assets:
            symbol = asset.get("symbol", "")
            name = asset.get("name", "")
            
            # 映射到标准符号
            symbol_map = {
                "XAU": "GC=F",
                "Gold": "GC=F",
                "BTC": "BTC",
                "ETH": "ETH"
            }
            
            standard_symbol = symbol_map.get(symbol, symbol)
            
            symbols.append({
                "symbol": standard_symbol,
                "name": name,
                "description": f"{name} (通过 MCP 获取)"
            })
        
        return symbols


# 创建全局实例
asset_price_mcp_client = AssetPriceMCPClient()