"""
MCP客户端工厂
支持多种MCP接入方式：本地进程、Smithery、自定义HTTP
"""
import asyncio
import json
import subprocess
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
import httpx
import os


class MCPTransportType(str, Enum):
    """MCP传输类型"""
    STDIO = "stdio"           # 标准输入输出（本地进程）
    HTTP = "http"             # HTTP服务
    SMITHERY = "smithery"     # Smithery云服务
    CUSTOM = "custom"         # 自定义


class MCPClientFactory:
    """MCP客户端工厂类"""
    
    @staticmethod
    def create_client(
        transport_type: MCPTransportType = MCPTransportType.STDIO,
        server_command: List[str] = None,
        http_url: str = None,
        smithery_token: str = None,
        smithery_mcp_name: str = None
    ):
        """
        创建MCP客户端
        
        Args:
            transport_type: 传输类型
            server_command: stdio模式的启动命令
            http_url: HTTP模式的URL
            smithery_token: Smithery的API token
            smithery_mcp_name: Smithery的MCP名称
        
        Returns:
            MCP客户端实例
        """
        if transport_type == MCPTransportType.STDIO:
            return StdioMCPClient(server_command)
        elif transport_type == MCPTransportType.HTTP:
            return HTTPMCPClient(http_url)
        elif transport_type == MCPTransportType.SMITHERY:
            return SmitheryMCPClient(smithery_token, smithery_mcp_name)
        else:
            raise ValueError(f"不支持的传输类型: {transport_type}")


class StdioMCPClient:
    """STDIO模式MCP客户端（本地进程）"""
    
    def __init__(self, server_command: List[str]):
        self.server_command = server_command
        self.process = None
        self.request_id = 0
        self.initialized = False
    
    async def __aenter__(self):
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.stop()
    
    async def start(self):
        """启动MCP服务器进程"""
        try:
            self.process = await asyncio.create_subprocess_exec(
                *self.server_command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            await asyncio.sleep(2)
            await self._initialize()
        except Exception as e:
            print(f"启动MCP服务器失败: {e}")
            raise
    
    async def stop(self):
        """停止MCP服务器"""
        if self.process:
            self.process.terminate()
            await self.process.wait()
            self.process = None
        self.initialized = False
    
    async def _initialize(self):
        """初始化MCP会话"""
        try:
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
                await self._send_notification({
                    "jsonrpc": "2.0",
                    "method": "notifications/initialized"
                })
                self.initialized = True
                print(f"MCP客户端初始化成功 (stdio: {' '.join(self.server_command)})")
        except Exception as e:
            print(f"MCP初始化失败: {e}")
            raise
    
    async def _send_request(self, request: Dict) -> Optional[Dict]:
        """发送JSON-RPC请求"""
        if not self.process or not self.process.stdin:
            raise Exception("MCP服务器未运行")
        
        try:
            request_json = json.dumps(request) + "\n"
            self.process.stdin.write(request_json)
            await self.process.stdin.drain()
            
            response_line = await self.process.stdout.readline()
            if not response_line:
                raise Exception("无法读取MCP响应")
            
            return json.loads(response_line.strip())
        except Exception as e:
            print(f"发送MCP请求失败: {e}")
            return None
    
    async def _send_notification(self, notification: Dict):
        """发送JSON-RPC通知"""
        if not self.process or not self.process.stdin:
            raise Exception("MCP服务器未运行")
        
        try:
            notification_json = json.dumps(notification) + "\n"
            self.process.stdin.write(notification_json)
            await self.process.stdin.drain()
        except Exception as e:
            print(f"发送MCP通知失败: {e}")
    
    def _next_id(self) -> int:
        """生成下一个请求ID"""
        self.request_id += 1
        return self.request_id
    
    async def call_tool(self, tool_name: str, arguments: Dict = None) -> Any:
        """调用MCP工具"""
        if not self.initialized:
            raise Exception("MCP客户端未初始化")
        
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
            print(f"调用MCP工具失败: {e}")
            return None
    
    async def list_tools(self) -> List[Dict]:
        """列出所有可用工具"""
        try:
            response = await self._send_request({
                "jsonrpc": "2.0",
                "id": self._next_id(),
                "method": "tools/list"
            })
            
            if response and "result" in response:
                return response["result"].get("tools", [])
            return []
        except Exception as e:
            print(f"获取工具列表失败: {e}")
            return []


class HTTPMCPClient:
    """HTTP模式MCP客户端"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass
    
    async def call_tool(self, tool_name: str, arguments: Dict = None) -> Any:
        """调用MCP工具"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/tools/call",
                    json={
                        "name": tool_name,
                        "arguments": arguments or {}
                    }
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print(f"调用HTTP MCP工具失败: {e}")
            return None
    
    async def list_tools(self) -> List[Dict]:
        """列出所有可用工具"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(f"{self.base_url}/tools/list")
                response.raise_for_status()
                data = response.json()
                return data.get("tools", [])
        except Exception as e:
            print(f"获取工具列表失败: {e}")
            return []


class SmitheryMCPClient:
    """Smithery模式MCP客户端（云服务）"""
    
    def __init__(self, token: str, mcp_name: str):
        self.token = token
        self.mcp_name = mcp_name
        self.base_url = "https://api.smithery.ai/v1"
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass
    
    async def call_tool(self, tool_name: str, arguments: Dict = None) -> Any:
        """调用Smithery MCP工具"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/tools/call",
                    headers={
                        "Authorization": f"Bearer {self.token}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "mcp": self.mcp_name,
                        "tool": tool_name,
                        "arguments": arguments or {}
                    }
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print(f"调用Smithery工具失败: {e}")
            return None
    
    async def list_tools(self) -> List[Dict]:
        """列出所有可用工具"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/mcps/{self.mcp_name}/tools",
                    headers={"Authorization": f"Bearer {self.token}"}
                )
                response.raise_for_status()
                data = response.json()
                return data.get("tools", [])
        except Exception as e:
            print(f"获取工具列表失败: {e}")
            return []


class MCPToolWrapper:
    """MCP工具包装器，将MCP工具转换为LangChain工具"""
    
    def __init__(
        self,
        mcp_client: Any,
        tool_name: str,
        tool_description: str,
        tool_schema: Dict = None
    ):
        self.mcp_client = mcp_client
        self.tool_name = tool_name
        self.tool_description = tool_description
        self.tool_schema = tool_schema or {}
    
    def __call__(self, **kwargs) -> str:
        """
        同步调用（LangChain需要）
        
        Args:
            **kwargs: 工具参数
        
        Returns:
            工具执行结果
        """
        try:
            # 在同步上下文中运行异步方法
            loop = asyncio.get_event_loop()
            result = loop.run_until_complete(
                self.mcp_client.call_tool(self.tool_name, kwargs)
            )
            
            if result:
                # 提取content中的文本
                if isinstance(result, dict) and "content" in result:
                    content = result["content"]
                    if isinstance(content, list):
                        texts = [item.get("text", "") for item in content if item.get("type") == "text"]
                        return "\n".join(texts)
                    return str(content)
                return json.dumps(result, ensure_ascii=False)
            return "工具调用返回空结果"
        
        except Exception as e:
            return f"工具调用失败: {str(e)}"
    
    @property
    def name(self) -> str:
        """工具名称"""
        return self.tool_name
    
    @property
    def description(self) -> str:
        """工具描述"""
        return self.tool_description
    
    @property
    def args_schema(self) -> type:
        """参数模式"""
        from pydantic import BaseModel, Field
        from typing import Any
        
        # 动态创建参数模型
        if self.tool_schema:
            fields = {}
            for prop_name, prop_info in self.tool_schema.get("properties", {}).items():
                field_type = self._get_python_type(prop_info.get("type", "string"))
                fields[prop_name] = (
                    field_type,
                    Field(
                        default=prop_info.get("default"),
                        description=prop_info.get("description", "")
                    )
                )
            
            return type(f"{self.tool_name}Args", (BaseModel,), fields)
        
        # 默认模型
        class DefaultArgs(BaseModel):
            arguments: Dict[str, Any] = Field(default_factory=dict, description="工具参数")
        
        return DefaultArgs
    
    def _get_python_type(self, json_type: str) -> type:
        """将JSON类型转换为Python类型"""
        type_map = {
            "string": str,
            "number": float,
            "integer": int,
            "boolean": bool,
            "array": list,
            "object": dict
        }
        return type_map.get(json_type, str)