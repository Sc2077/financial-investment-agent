"""
应用配置管理
"""
from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List, Union


class Settings(BaseSettings):
    """应用配置"""
    
    # 数据库配置
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/financial_agent"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "financial_agent"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"
    
    # JWT配置
    JWT_SECRET_KEY: str = "your-secret-key-change-this-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # 认证配置
    ENABLE_AUTH: bool = True  # 是否启用认证（开发时可设置为false）
    
    # Ollama配置
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "deepseek-chat"
    
    # API配置
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_RELOAD: bool = True
    
    # CORS配置 - 支持字符串或列表
    CORS_ORIGINS: Union[str, List[str]] = ["http://localhost:5173", "http://localhost:3000"]
    
    @field_validator('CORS_ORIGINS', mode='before')
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(',')]
        return v
    
    # 黄金价格数据源配置
    GOLD_PRICE_SOURCE: str = "tencent"  # 数据源: "tencent" (腾讯财经) 或 "mcp" (Asset Price MCP)
    ENABLE_MCP_FALLBACK: bool = True  # 是否启用 MCP 作为备用数据源
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()