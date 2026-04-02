# Financial Investment Agent - 项目上下文文档

## 项目概览

Financial Investment Agent 是一个全栈金融投资智能助手，专注于黄金投资分析。该项目结合了现代 Web 技术、AI 大语言模型和金融数据分析，为用户提供智能化的投资建议和市场分析服务。

### 核心功能

- **智能对话助手**：基于 LangChain Agent 的 AI 对话系统，能够回答投资相关问题
- **实时价格查询**：通过 yfinance 获取黄金及相关贵金属的实时价格
- **历史数据分析**：分析历史价格数据，识别趋势和模式
- **技术指标计算**：计算和解释各种技术指标（MA、MACD、RSI等）
- **投资建议生成**：基于市场分析生成个性化的投资建议
- **新闻资讯分析**：获取并分析新闻对黄金市场的影响，包括情感分析
- **用户认证系统**：基于 JWT 的用户认证和授权
- **对话历史管理**：保存和管理用户的对话历史
- **记忆系统**：基于向量数据库的长期记忆存储

### 技术架构

#### 后端技术栈
- **Web 框架**：FastAPI 0.109.0
- **数据库**：PostgreSQL 16 + pgvector 扩展
- **ORM**：SQLAlchemy 2.0.25（异步）
- **AI 框架**：
  - LangChain 0.1.10
  - LangGraph 0.0.28
  - LangChain OpenAI 0.0.8
  - LangChain Community 0.0.25
  - LangChain PostgreSQL 0.0.1
  - LangChain Ollama 0.1.0
- **LLM 服务**：Ollama（使用 deepseek-chat 模型）
- **金融数据**：yfinance 0.2.36
- **认证**：python-jose + passlib（JWT + bcrypt）
- **数据处理**：pandas 2.2.1 + numpy 1.26.4
- **HTTP 客户端**：httpx 0.26.0 + aiohttp 3.9.1

#### 前端技术栈
- **框架**：Vue 3.4.15 + TypeScript 5.3.3
- **构建工具**：Vite 5.0.11
- **UI 组件库**：Element Plus 2.5.6
- **状态管理**：Pinia 2.1.7
- **路由**：Vue Router 4.2.5
- **数据可视化**：ECharts 5.4.3 + vue-echarts 6.6.8
- **HTTP 客户端**：Axios 1.6.5
- **图标库**：@element-plus/icons-vue 2.3.1

#### 部署技术
- **容器化**：Docker + Docker Compose
- **Web 服务器**：Nginx（前端反向代理）
- **进程管理**：Uvicorn（ASGI 服务器）

## 项目结构

```
financial-investment-agent/
├── backend/                    # 后端服务
│   ├── app/
│   │   ├── main.py            # FastAPI 应用入口
│   │   ├── api/               # API 路由
│   │   │   ├── auth.py        # 认证接口
│   │   │   ├── conversation.py # 对话接口
│   │   │   ├── gold_price.py  # 黄金价格接口
│   │   │   ├── investment.py  # 投资分析接口
│   │   │   └── news.py        # 新闻资讯接口
│   │   ├── core/              # 核心配置
│   │   │   ├── config.py      # 配置管理
│   │   │   ├── database.py    # 数据库连接
│   │   │   ├── deps.py        # 依赖注入
│   │   │   └── security.py    # 安全相关
│   │   ├── models/            # SQLAlchemy 模型
│   │   │   ├── base.py        # 基础模型
│   │   │   ├── user.py        # 用户模型
│   │   │   ├── conversation.py # 对话模型
│   │   │   ├── message.py     # 消息模型
│   │   │   ├── price_history.py # 价格历史模型
│   │   │   ├── news.py        # 新闻模型
│   │   │   ├── investment_recommendation.py # 投资建议模型
│   │   │   ├── document_chunk.py # 文档分块模型
│   │   │   ├── memory_item.py # 记忆条目模型
│   │   │   └── memory_vector_store.py # 记忆向量存储模型
│   │   ├── schemas/           # Pydantic 模式
│   │   │   ├── user.py        # 用户模式
│   │   │   ├── conversation.py # 对话模式
│   │   │   ├── gold_price.py  # 黄金价格模式
│   │   │   ├── investment.py  # 投资分析模式
│   │   │   └── news.py        # 新闻模式
│   │   ├── services/          # 业务逻辑层
│   │   │   ├── agent_service.py    # AI Agent 服务
│   │   │   ├── auth_service.py     # 认证服务
│   │   │   ├── conversation_service.py # 对话服务
│   │   │   ├── gold_service.py     # 黄金价格服务
│   │   │   ├── investment_service.py # 投资分析服务
│   │   │   └── news_service.py     # 新闻服务
│   │   ├── tools/             # LangChain 工具
│   │   │   ├── analysis_tool.py    # 分析工具
│   │   │   ├── history_tool.py     # 历史数据工具
│   │   │   ├── news_tool.py        # 新闻工具
│   │   │   └── price_tool.py       # 价格工具
│   │   └── utils/             # 工具函数
│   │       └── yfinance_client.py  # yfinance 客户端
│   ├── requirements.txt       # Python 依赖
│   ├── Dockerfile             # 后端 Docker 镜像
│   └── .env.example           # 环境变量示例
│
├── frontend/                   # 前端服务
│   ├── src/
│   │   ├── App.vue            # 根组件
│   │   ├── main.ts            # 应用入口
│   │   ├── api/               # API 客户端
│   │   │   ├── auth.ts        # 认证 API
│   │   │   ├── chat.ts        # 对话 API
│   │   │   ├── goldPrice.ts   # 黄金价格 API
│   │   │   ├── investment.ts  # 投资 API
│   │   │   ├── news.ts        # 新闻 API
│   │   │   └── index.ts       # API 配置
│   │   ├── router/            # 路由配置
│   │   │   └── index.ts
│   │   ├── stores/            # Pinia 状态管理
│   │   │   ├── index.ts
│   │   │   └── user.ts        # 用户状态
│   │   └── views/             # 页面组件
│   │       ├── Layout.vue     # 布局组件
│   │       ├── Login.vue      # 登录页
│   │       ├── Dashboard.vue  # 仪表板
│   │       ├── Chat.vue       # 对话页面
│   │       ├── GoldPrice.vue  # 黄金价格页面
│   │       ├── HistoryAnalysis.vue # 历史分析页面
│   │       ├── InvestmentAdvice.vue # 投资建议页面
│   │       └── NewsAnalysis.vue # 新闻分析页面
│   ├── package.json           # Node.js 依赖
│   ├── tsconfig.json          # TypeScript 配置
│   ├── vite.config.ts         # Vite 配置
│   ├── index.html             # HTML 入口
│   ├── nginx.conf             # Nginx 配置
│   ├── Dockerfile             # 前端 Docker 镜像
│   └── .env.development       # 开发环境变量
│
├── docker/                     # Docker 配置
│   └── init.sql               # 数据库初始化脚本
│
└── docker-compose.yml          # Docker Compose 配置
```

## 数据库结构

### 核心表

1. **users** - 用户表
   - 存储用户账号信息
   - 包含用户名、邮箱、密码哈希等
   - 默认管理员用户：admin/admin123（生产环境需修改）

2. **conversations** - 对话表
   - 存储用户的对话会话
   - 关联用户 ID

3. **messages** - 消息表
   - 存储对话中的所有消息
   - 包含角色（user/assistant）和内容

4. **price_history** - 价格历史表
   - 存储金融产品的历史价格数据
   - 包含开盘价、最高价、最低价、收盘价、成交量

5. **news** - 新闻表
   - 存储金融新闻资讯
   - 包含情感分析结果

6. **investment_recommendations** - 投资建议表
   - 存储生成的投资建议
   - 包含建议类型、目标价格、风险等级

7. **document_chunks** - 文档分块表
   - 用于 RAG（检索增强生成）
   - 存储文本分块和向量嵌入

8. **memory_items** - 记忆条目表
   - 存储长期记忆
   - 包含重要性评分、标签、去重哈希

9. **memory_vector_store** - 记忆向量存储表
   - 存储记忆的向量嵌入
   - 支持语义搜索

### 向量索引

- 使用 pgvector 的 ivfflat 索引
- 余弦相似度（vector_cosine_ops）
- 用于语义搜索和 RAG 检索

## 环境配置

### 后端环境变量（.env）

```bash
# 数据库配置
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/financial_agent
DB_HOST=localhost
DB_PORT=5432
DB_NAME=financial_agent
DB_USER=postgres
DB_PASSWORD=postgres

# JWT 配置
JWT_SECRET_KEY=your-secret-key-change-this-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# Ollama 配置
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=deepseek-chat

# API 配置
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=True

# CORS 配置
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### 前端环境变量（.env.development）

```bash
VITE_API_BASE_URL=http://localhost:8000/api
```

## 构建和运行

### 前置要求

- Python 3.12+
- Node.js 18+
- Docker & Docker Compose（可选，用于容器化部署）
- Ollama（用于本地 LLM）

### 本地开发

#### 1. 启动数据库

```bash
# 使用 Docker Compose 启动数据库
docker-compose up -d postgres

# 或者手动启动 PostgreSQL
```

#### 2. 配置环境变量

```bash
# 后端
cd backend
cp .env.example .env
# 编辑 .env 文件，配置数据库连接等

# 前端
cd ../frontend
# .env.development 已配置，无需修改
```

#### 3. 安装依赖

```bash
# 后端
cd backend
pip install -r requirements.txt

# 前端
cd ../frontend
npm install
```

#### 4. 启动 Ollama

```bash
# 安装 Ollama（如果未安装）
# 从 https://ollama.com 下载安装

# 拉取 deepseek-chat 模型
ollama pull deepseek-chat

# 启动 Ollama 服务
ollama serve
```

#### 5. 启动后端服务

```bash
cd backend
python -m app.main
# 或使用 uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端 API 文档：http://localhost:8000/docs

#### 6. 启动前端服务

```bash
cd frontend
npm run dev
```

前端应用：http://localhost:5173

### Docker 部署

#### 完整部署（包含数据库）

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down

# 停止并删除数据卷
docker-compose down -v
```

#### 服务访问

- 前端：http://localhost
- 后端 API：http://localhost:8000
- API 文档：http://localhost:8000/docs
- 数据库：localhost:5432

### 构建生产镜像

```bash
# 构建后端镜像
docker build -t financial-agent-backend ./backend

# 构建前端镜像
docker build -t financial-agent-frontend ./frontend
```

## API 端点

### 认证相关（/api/auth）

- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `POST /api/auth/refresh` - 刷新令牌
- `GET /api/auth/me` - 获取当前用户信息

### 黄金价格（/api/gold-price）

- `GET /api/gold-price/current` - 获取当前价格
- `GET /api/gold-price/history` - 获取历史价格
- `GET /api/gold-price/statistics` - 获取价格统计
- `GET /api/gold-price/indicators` - 计算技术指标

### 对话（/api/conversation）

- `GET /api/conversation` - 获取对话列表
- `POST /api/conversation` - 创建新对话
- `GET /api/conversation/{id}` - 获取对话详情
- `DELETE /api/conversation/{id}` - 删除对话
- `POST /api/conversation/chat` - 发送消息（流式响应）

### 投资分析（/api/investment）

- `POST /api/investment/analyze` - 分析市场趋势
- `POST /api/investment/recommendation` - 生成投资建议
- `GET /api/investment/history` - 获取投资建议历史

### 新闻资讯（/api/news）

- `GET /api/news/latest` - 获取最新新闻
- `GET /api/news/search` - 搜索新闻
- `POST /api/news/sentiment` - 分析新闻情感
- `POST /api/news/impact` - 分析新闻影响

## 开发约定

### 代码风格

**Python（后端）：**
- 遵循 PEP 8 规范
- 使用类型注解（Type Hints）
- 使用异步编程（async/await）
- Pydantic 模型用于数据验证
- SQLAlchemy 用于数据库操作

**TypeScript（前端）：**
- 使用 TypeScript 严格模式
- Vue 3 Composition API
- 组件命名使用 PascalCase
- 文件命名使用 kebab-case
- 使用 Pinia 进行状态管理

### 目录结构约定

- **后端**：按功能模块分层（api/models/schemas/services/tools）
- **前端**：按类型分层（api/router/stores/views）

### Git 提交约定

使用语义化提交信息：

- `feat:` - 新功能
- `fix:` - 修复 bug
- `docs:` - 文档更新
- `style:` - 代码格式（不影响功能）
- `refactor:` - 重构
- `test:` - 测试相关
- `chore:` - 构建/工具相关

### 测试

**后端测试：**
```bash
cd backend
pytest tests/
```

**前端测试：**
```bash
cd frontend
npm run test
```

### 安全最佳实践

1. **密码加密**：使用 bcrypt 进行密码哈希
2. **JWT 认证**：使用 JWT 进行用户认证
3. **CORS 配置**：仅允许受信任的源
4. **SQL 注入防护**：使用 ORM（SQLAlchemy）
5. **XSS 防护**：前端使用 Vue 的自动转义
6. **环境变量**：敏感信息存储在环境变量中
7. **依赖更新**：定期更新依赖以修复安全漏洞

## AI Agent 系统

### Agent 架构

项目使用 LangChain Agent 作为核心 AI 系统：

- **LLM**：通过 Ollama 使用 deepseek-chat 模型
- **工具集**：包含价格查询、历史分析、新闻分析等工具
- **记忆管理**：使用 LangGraph 的 MemorySaver
- **流式响应**：支持流式输出，提升用户体验

### 可用工具

1. **价格工具**（price_tool.py）
   - `get_current_gold_price` - 获取当前价格
   - `get_gold_price_history` - 获取历史价格
   - `get_price_statistics` - 获取价格统计

2. **历史分析工具**（history_tool.py）
   - `calculate_technical_indicators` - 计算技术指标
   - `analyze_market_trend` - 分析市场趋势

3. **新闻工具**（news_tool.py）
   - `search_gold_news` - 搜索黄金新闻
   - `analyze_news_sentiment` - 分析新闻情感
   - `get_latest_news` - 获取最新新闻
   - `analyze_news_impact` - 分析新闻影响

4. **分析工具**（analysis_tool.py）
   - `generate_investment_recommendation` - 生成投资建议

### Agent Prompt

Agent 被设计为专业的黄金投资顾问，遵循以下原则：

- 提供客观、准确的数据和分析
- 明确说明投资风险，不做保证收益的承诺
- 基于数据和事实给出建议，避免主观臆断
- 对用户的投资决策负责，提醒风险
- 保持专业、友好的沟通风格

## 故障排查

### 常见问题

1. **数据库连接失败**
   - 检查 PostgreSQL 是否运行
   - 验证 DATABASE_URL 配置
   - 确认数据库已创建

2. **Ollama 连接失败**
   - 确认 Ollama 服务已启动
   - 验证 OLLAMA_BASE_URL 配置
   - 检查模型是否已下载

3. **前端无法连接后端**
   - 检查 CORS 配置
   - 验证 API_BASE_URL 配置
   - 确认后端服务已启动

4. **Docker 容器无法启动**
   - 检查端口是否被占用
   - 查看容器日志：`docker-compose logs`
   - 确认 Docker 守护进程运行

### 日志查看

```bash
# 查看后端日志
docker-compose logs -f backend

# 查看前端日志
docker-compose logs -f frontend

# 查看数据库日志
docker-compose logs -f postgres
```

## 性能优化

### 后端优化

- 使用异步数据库连接池
- 实现请求缓存（Redis）
- 使用 pgvector 索引加速向量搜索
- API 响应压缩

### 前端优化

- 代码分割和懒加载
- 图片优化和懒加载
- 使用虚拟滚动处理大数据列表
- 实现客户端缓存

## 扩展功能建议

1. **多语言支持**：添加国际化（i18n）
2. **更多金融产品**：扩展到股票、外汇等
3. **实时数据**：集成 WebSocket 实现实时推送
4. **移动端应用**：开发 React Native 或 Flutter 应用
5. **高级分析**：添加机器学习预测模型
6. **社交功能**：用户分享和评论
7. **通知系统**：价格提醒和新闻推送

## 许可证

请查看项目根目录的 LICENSE 文件。

## 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 发起 Pull Request

---

**最后更新时间**：2026年3月31日