# 实施计划 1: 后端基础设施

> **目标**: 初始化后端项目、配置数据库、创建用户认证系统

**架构**: 使用 FastAPI + SQLAlchemy + PostgreSQL，采用分层架构（路由/服务/模型）

**技术栈**: FastAPI, SQLAlchemy, Pydantic, PostgreSQL, JWT, bcrypt

---

## Chunk 1: 项目初始化与配置

### 1.1 创建后端目录结构和依赖文件

**文件:**
- 创建: `backend/requirements.txt`
- 创建: `backend/.env.example`
- 创建: `backend/app/__init__.py`
- 创建: `backend/app/main.py`

- [ ] **Step 1: 创建 requirements.txt**

```txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
sqlalchemy==2.0.25
pydantic==2.5.3
pydantic-settings==2.1.0
psycopg2-binary==2.9.9
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
httpx==0.26.0
python-docx==1.1.0
openpyxl==3.1.2
alembic==1.13.1
python-dotenv==1.0.0
```

- [ ] **Step 2: 创建 .env.example**

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/breeding_db

# JWT
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
REFRESH_TOKEN_EXPIRE_DAYS=7

# LLM (可选，默认配置)
DEFAULT_LLM_PROVIDER=openai
```

- [ ] **Step 3: 创建 app/main.py**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.router import api_router

app = FastAPI(
    title="育种科研项目申报系统",
    description="AI育种项目申报管理平台",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")

@app.get("/health")
async def health_check():
    return {"status": "ok"}
```

- [ ] **Step 4: 创建配置模块**

创建 `backend/app/core/__init__.py`, `backend/app/core/config.py`, `backend/app/core/security.py`

```python
# backend/app/core/config.py
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    DEFAULT_LLM_PROVIDER: str = "openai"

    class Config:
        env_file = ".env"

settings = Settings()
```

```python
# backend/app/core/security.py
from datetime import datetime, timedelta
from typing import Optional
from jose import jwt
from passlib.context import CryptContext
from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def decode_token(token: str) -> dict:
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
```

- [ ] **Step 5: Commit**

```bash
cd backend
git init
git add requirements.txt .env.example app/core app/main.py
git commit -m "feat: 初始化后端项目结构和配置"
```

---

## Chunk 2: 数据库模型

### 2.1 创建数据库基础模型

**文件:**
- 创建: `backend/app/models/base.py`
- 创建: `backend/app/models/user.py`
- 创建: `backend/app/models/organization.py`
- 创建: `backend/app/database.py`

- [ ] **Step 1: 创建数据库连接**

```python
# backend/app/database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

```python
# backend/app/models/base.py
import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base

class TimestampMixin:
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

class UUIDMixin:
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
```

- [ ] **Step 2: 创建用户模型**

```python
# backend/app/models/user.py
from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin

class User(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "users"

    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)  # superadmin, organization, filler
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=True)
    status = Column(String(50), default="active")  # active, disabled

    organization = relationship("Organization", back_populates="users")
```

- [ ] **Step 3: 创建组织单位模型**

```python
# backend/app/models/organization.py
from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin

class Organization(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "organizations"

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(50), nullable=True)
    status = Column(String(50), default="active")  # active, disabled

    users = relationship("User", back_populates="organization")
    projects = relationship("Project", back_populates="organization")
```

- [ ] **Step 4: Commit**

```bash
git add app/database.py app/models/
git commit -m "feat: 添加数据库连接和基础模型"
```

---

## Chunk 3: 用户认证 API

### 3.1 创建认证路由和服务

**文件:**
- 创建: `backend/app/schemas/user.py`
- 创建: `backend/app/schemas/auth.py`
- 创建: `backend/app/services/auth_service.py`
- 创建: `backend/app/api/auth.py`
- 创建: `backend/app/api/router.py`

- [ ] **Step 1: 创建 Pydantic Schemas**

```python
# backend/app/schemas/user.py
from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import UUID

class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str
    role: str = "filler"
    organization_id: Optional[UUID] = None

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    status: Optional[str] = None

class UserResponse(UserBase):
    id: UUID
    role: str
    organization_id: Optional[UUID]
    status: str

    class Config:
        from_attributes = True
```

```python
# backend/app/schemas/auth.py
from pydantic import BaseModel, EmailStr
from typing import Optional

class LoginRequest(BaseModel):
    username: str
    password: str

class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: str = "filler"
    organization_id: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshTokenRequest(BaseModel):
    refresh_token: str
```

- [ ] **Step 2: 创建认证服务**

```python
# backend/app/services/auth_service.py
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.organization import Organization
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token, decode_token
from typing import Optional
from uuid import UUID

class AuthService:
    @staticmethod
    def register(db: Session, username: str, email: str, password: str, role: str, organization_id: Optional[str] = None) -> User:
        password_hash = get_password_hash(password)
        org_id = UUID(organization_id) if organization_id else None

        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            role=role,
            organization_id=org_id
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def authenticate(db: Session, username: str, password: str) -> Optional[User]:
        user = db.query(User).filter(User.username == username).first()
        if not user or not verify_password(password, user.password_hash):
            return None
        return user

    @staticmethod
    def create_tokens(user: User) -> dict:
        token_data = {"sub": str(user.id), "username": user.username, "role": user.role}
        return {
            "access_token": create_access_token(token_data),
            "refresh_token": create_refresh_token(token_data),
            "token_type": "bearer"
        }

    @staticmethod
    def refresh_access_token(refresh_token: str) -> Optional[dict]:
        try:
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                return None
            return {"access_token": create_access_token({"sub": payload["sub"], "username": payload["username"], "role": payload["role"]})}
        except:
            return None
```

- [ ] **Step 3: 创建认证路由**

```python
# backend/app/api/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, RefreshTokenRequest
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService

router = APIRouter()

@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = AuthService.authenticate(db, request.username, request.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    return AuthService.create_tokens(user)

@router.post("/register", response_model=UserResponse)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    return AuthService.register(db, request.username, request.email, request.password, request.role, request.organization_id)

@router.post("/refresh", response_model=TokenResponse)
def refresh_token(request: RefreshTokenRequest):
    result = AuthService.refresh_access_token(request.refresh_token)
    if not result:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的刷新令牌")
    return {**result, "refresh_token": request.refresh_token, "token_type": "bearer"}
```

- [ ] **Step 4: 创建路由汇总**

```python
# backend/app/api/router.py
from fastapi import APIRouter
from app.api import auth

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
```

- [ ] **Step 5: 测试认证功能**

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# 测试注册
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"password123","role":"superadmin"}'

# 测试登录
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"password123"}'
```

- [ ] **Step 6: Commit**

```bash
git add app/schemas app/services app/api/auth.py app/api/router.py
git commit -m "feat: 添加用户认证系统"
```

---

## Chunk 4: 用户管理 API

### 4.1 创建用户 CRUD 接口

**文件:**
- 创建: `backend/app/api/users.py`

- [ ] **Step 1: 创建用户 API**

```python
# backend/app/api/users.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.core.security import get_password_hash
from app.api.auth import get_current_user

router = APIRouter()

def get_admin_user(current_user: User = Depends(get_current_user)):
    if current_user.role != "superadmin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="需要管理员权限")
    return current_user

@router.get("", response_model=List[UserResponse])
def list_users(skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    return db.query(User).offset(skip).limit(limit).all()

@router.post("", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    db_user = User(
        username=user.username,
        email=user.email,
        password_hash=get_password_hash(user.password),
        role=user.role,
        organization_id=user.organization_id
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    return user

@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: UUID, user: UserUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    if user.username:
        db_user.username = user.username
    if user.email:
        db_user.email = user.email
    if user.password:
        db_user.password_hash = get_password_hash(user.password)
    if user.status:
        db_user.status = user.status

    db.commit()
    db.refresh(db_user)
    return db_user

@router.delete("/{user_id}")
def delete_user(user_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    db.delete(db_user)
    db.commit()
    return {"message": "删除成功"}
```

- [ ] **Step 2: 更新路由注册**

```python
# backend/app/api/router.py 添加
from app.api import users
api_router.include_router(users.router, prefix="/users", tags=["用户管理"])
```

- [ ] **Step 3: 添加依赖**

在 `backend/app/api/auth.py` 添加:

```python
from app.models.user import User
from app.core.security import decode_token
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)) -> User:
    token = credentials.credentials
    payload = decode_token(token)
    if payload.get("type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的访问令牌")

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    if user.status != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="用户已被禁用")
    return user
```

- [ ] **Step 4: Commit**

```bash
git add app/api/users.py
git commit -m "feat: 添加用户管理 API"
```

---

## 实施完成检查清单

- [ ] 后端项目结构创建
- [ ] 数据库连接配置
- [ ] 用户认证 (注册/登录/JWT)
- [ ] 用户管理 CRUD
- [ ] 所有代码提交
