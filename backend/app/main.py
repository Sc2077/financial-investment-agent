"""
FastAPI应用主入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    print("🚀 Financial Investment Agent 启动中...")
    yield
    # 关闭时执行
    print("👋 Financial Investment Agent 已关闭")


# 创建FastAPI应用
app = FastAPI(
    title="Financial Investment Agent API",
    description="金融投资智能助手API - 黄金投资分析",
    version="1.0.0",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "Financial Investment Agent API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


# 导入路由
from app.api import auth, gold_price, conversation, investment, news
app.include_router(auth.router, prefix="/api", tags=["认证"])
app.include_router(gold_price.router, prefix="/api", tags=["黄金价格"])
app.include_router(conversation.router, prefix="/api", tags=["对话"])
app.include_router(investment.router, prefix="/api", tags=["投资分析"])
app.include_router(news.router, prefix="/api", tags=["新闻资讯"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD
    )