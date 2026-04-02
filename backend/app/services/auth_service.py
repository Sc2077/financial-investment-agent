"""
认证服务
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import uuid4

from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, Token, TokenResponse
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.config import settings
from datetime import timedelta


class AuthService:
    """认证服务类"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def register(self, user_data: UserCreate) -> User:
        """
        用户注册
        
        Args:
            user_data: 用户创建数据
        
        Returns:
            创建的用户对象
        
        Raises:
            ValueError: 用户名或邮箱已存在时抛出
        """
        # 检查用户名是否已存在
        result = await self.db.execute(
            select(User).where(User.username == user_data.username)
        )
        if result.scalar_one_or_none():
            raise ValueError("用户名已存在")
        
        # 检查邮箱是否已存在
        result = await self.db.execute(
            select(User).where(User.email == user_data.email)
        )
        if result.scalar_one_or_none():
            raise ValueError("邮箱已存在")
        
        # 创建用户
        user = User(
            id=str(uuid4()),
            username=user_data.username,
            email=user_data.email,
            password_hash=get_password_hash(user_data.password)
        )
        
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        
        return user
    
    async def login(self, login_data: UserLogin) -> Token:
        """
        用户登录
        
        Args:
            login_data: 登录数据
        
        Returns:
            访问令牌
        
        Raises:
            ValueError: 用户名或密码错误时抛出
        """
        # 查询用户
        result = await self.db.execute(
            select(User).where(User.username == login_data.username)
        )
        user = result.scalar_one_or_none()
        
        if not user or not verify_password(login_data.password, user.password_hash):
            raise ValueError("用户名或密码错误")
        
        # 创建访问令牌
        access_token_expires = timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username},
            expires_delta=access_token_expires
        )
        
        return Token(access_token=access_token, token_type="bearer")
    
    async def get_user_by_id(self, user_id: str) -> User:
        """
        根据ID获取用户
        
        Args:
            user_id: 用户ID
        
        Returns:
            用户对象
        
        Raises:
            ValueError: 用户不存在时抛出
        """
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            raise ValueError("用户不存在")
        
        return user
    
    async def get_user_by_username(self, username: str) -> User:
        """
        根据用户名获取用户
        
        Args:
            username: 用户名
        
        Returns:
            用户对象
        
        Raises:
            ValueError: 用户不存在时抛出
        """
        result = await self.db.execute(
            select(User).where(User.username == username)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            raise ValueError("用户不存在")
        
        return user