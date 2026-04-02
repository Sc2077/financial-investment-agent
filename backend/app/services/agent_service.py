"""
Agent核心服务
"""
from langchain_openai import ChatOpenAI
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from app.core.config import settings
from app.tools import ALL_TOOLS
import json
from typing import AsyncIterator


class AgentService:
    """Agent核心服务类"""
    
    def __init__(self):
        """初始化Agent服务"""
        # 初始化LLM（使用Ollama）
        self.llm = ChatOpenAI(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL + "/v1",
            api_key="dummy-key-for-ollama",  # Ollama 不需要真实的 API key
            temperature=0,
            streaming=True
        )
        
        # 初始化checkpoint saver
        self.checkpointer = MemorySaver()
        
        # 定义System Prompt
        self.system_prompt = """你是一个专业的黄金投资顾问AI助手，具备以下能力：

1. 实时价格查询：能够查询黄金及相关贵金属的实时价格
2. 历史数据分析：能够分析历史价格数据，识别趋势和模式
3. 技术指标计算：能够计算和解释各种技术指标（MA、MACD、RSI等）
4. 投资建议生成：能够基于市场分析生成投资建议
5. 新闻资讯分析：能够分析新闻对黄金市场的影响

请遵循以下原则：
- 提供客观、准确的数据和分析
- 明确说明投资风险，不做保证收益的承诺
- 基于数据和事实给出建议，避免主观臆断
- 对用户的投资决策负责，提醒风险
- 保持专业、友好的沟通风格

你可以使用以下工具：
- get_current_gold_price: 获取当前价格
- get_gold_price_history: 获取历史价格
- get_price_statistics: 获取价格统计
- calculate_technical_indicators: 计算技术指标
- analyze_market_trend: 分析市场趋势
- generate_investment_recommendation: 生成投资建议
- search_gold_news: 搜索黄金新闻
- analyze_news_sentiment: 分析新闻情感
- get_latest_news: 获取最新新闻
- analyze_news_impact: 分析新闻影响

在回答问题时：
1. 首先理解用户的问题和需求
2. 使用合适的工具获取相关信息
3. 基于工具返回的数据进行分析
4. 给出清晰、有根据的建议
5. 明确说明投资风险"""
        
        # 创建Prompt模板
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        # 创建Agent
        self.agent = create_tool_calling_agent(
            self.llm,
            ALL_TOOLS,
            self.prompt
        )
        
        # 创建Agent执行器
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=ALL_TOOLS,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=5
        )
    
    async def chat(
        self,
        message: str,
        thread_id: str = "default",
        chat_history: list = None
    ) -> AsyncIterator[str]:
        """
        异步对话（流式响应）
        
        Args:
            message: 用户消息
            thread_id: 会话ID
            chat_history: 对话历史
        
        Yields:
            流式响应文本
        """
        try:
            # 准备输入
            inputs = {
                "input": message,
                "chat_history": chat_history or []
            }
            
            # 配置
            config = {
                "configurable": {
                    "thread_id": thread_id
                }
            }
            
            # 执行Agent
            result = await self.agent_executor.ainvoke(inputs, config)
            output = result.get("output", "抱歉，我无法回答这个问题。")
            
            # 模拟流式输出（分块返回）
            chunk_size = 10
            for i in range(0, len(output), chunk_size):
                yield output[i:i + chunk_size]
        
        except Exception as e:
            yield f"\n[错误]: {str(e)}\n"
    
    async def chat_sync(
        self,
        message: str,
        thread_id: str = "default",
        chat_history: list = None
    ) -> str:
        """
        同步对话
        
        Args:
            message: 用户消息
            thread_id: 会话ID
            chat_history: 对话历史
        
        Returns:
            响应文本
        """
        try:
            # 准备输入
            inputs = {
                "input": message,
                "chat_history": chat_history or []
            }
            
            # 配置
            config = {
                "configurable": {
                    "thread_id": thread_id
                }
            }
            
            # 执行Agent
            result = await self.agent_executor.ainvoke(inputs, config)
            return result.get("output", "抱歉，我无法回答这个问题。")
        
        except Exception as e:
            return f"抱歉，处理您的请求时出错：{str(e)}"
    
    def get_chat_history(self, thread_id: str = "default") -> list:
        """
        获取对话历史
        
        Args:
            thread_id: 会话ID
        
        Returns:
            对话历史列表
        """
        # MemorySaver在内存中存储对话历史
        # 这里简化处理，实际应用中可以从数据库获取
        return []
    
    def clear_chat_history(self, thread_id: str = "default"):
        """
        清除对话历史
        
        Args:
            thread_id: 会话ID
        """
        # MemorySaver的清除逻辑
        # 实际应用中需要实现清除逻辑
        pass


# 创建全局实例
agent_service = AgentService()