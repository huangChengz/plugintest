# 实施计划 5: LLM 集成

> **目标**: 实现 LLM 配置管理、内容生成、润色功能

**架构**: 适配器模式支持多种 LLM 提供商

**技术栈**: FastAPI, httpx, python-docx

---

## Chunk 1: LLM 配置管理

### 1.1 创建 LLM 配置模型和 API

**文件:**
- 创建: `backend/app/models/llm.py`
- 创建: `backend/app/schemas/llm.py`
- 创建: `backend/app/api/llm_configs.py`

- [ ] **Step 1: 创建 LLM 配置模型**

```python
# backend/app/models/llm.py
from sqlalchemy import Column, String, Boolean
from app.models.base import Base, TimestampMixin, UUIDMixin

class LLMConfig(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "llm_configs"

    name = Column(String(100), nullable=False)
    provider = Column(String(50), nullable=False)  # openai, claude, zhipu, qwen, wenxin
    api_key = Column(String(255), nullable=False)
    base_url = Column(String(255), nullable=True)
    model = Column(String(100), nullable=False)
    is_default = Column(Boolean, default=False)
```

- [ ] **Step 2: 创建 Schema 和 API**

```python
# backend/app/schemas/llm.py
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class LLMConfigBase(BaseModel):
    name: str
    provider: str
    api_key: str
    base_url: Optional[str] = None
    model: str
    is_default: bool = False

class LLMConfigCreate(LLMConfigBase):
    pass

class LLMConfigUpdate(LLMConfigBase):
    pass

class LLMConfigResponse(LLMConfigBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

```python
# backend/app/api/llm_configs.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.llm import LLMConfig
from app.schemas.llm import LLMConfigCreate, LLMConfigUpdate, LLMConfigResponse
from app.api.auth import get_admin_user

router = APIRouter()

@router.get("", response_model=List[LLMConfigResponse])
def list_llm_configs(skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    return db.query(LLMConfig).offset(skip).limit(limit).all()

@router.post("", response_model=LLMConfigResponse)
def create_llm_config(config: LLMConfigCreate, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    if config.is_default:
        db.query(LLMConfig).update({"is_default": False})
    db_config = LLMConfig(**config.model_dump())
    db.add(db_config)
    db.commit()
    db.refresh(db_config)
    return db_config

@router.get("/{config_id}", response_model=LLMConfigResponse)
def get_llm_config(config_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    config = db.query(LLMConfig).filter(LLMConfig.id == config_id).first()
    if not config:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="配置不存在")
    return config

@router.put("/{config_id}", response_model=LLMConfigResponse)
def update_llm_config(config_id: UUID, config: LLMConfigUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    db_config = db.query(LLMConfig).filter(LLMConfig.id == config_id).first()
    if not db_config:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="配置不存在")

    if config.is_default:
        db.query(LLMConfig).filter(LLMConfig.id != config_id).update({"is_default": False})

    for key, value in config.model_dump(exclude_unset=True).items():
        setattr(db_config, key, value)

    db.commit()
    db.refresh(db_config)
    return db_config

@router.delete("/{config_id}")
def delete_llm_config(config_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    config = db.query(LLMConfig).filter(LLMConfig.id == config_id).first()
    if not config:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="配置不存在")
    db.delete(config)
    db.commit()
    return {"message": "删除成功"}
```

- [ ] **Step 3: 注册路由**

```python
# backend/app/api/router.py
from app.api import llm_configs
api_router.include_router(llm_configs.router, prefix="/llm-configs", tags=["LLM配置"])
```

- [ ] **Step 4: Commit**

```bash
git add app/models/llm.py app/schemas/llm.py app/api/llm_configs.py
git commit -m "feat: 添加 LLM 配置管理 API"
```

---

## Chunk 2: LLM 调用服务

### 2.1 创建 LLM 适配器和生成服务

**文件:**
- 创建: `backend/app/services/llm/adapter.py`
- 创建: `backend/app/services/llm/generator.py`

- [ ] **Step 1: 创建 LLM 适配器**

```python
# backend/app/services/llm/adapter.py
from abc import ABC, abstractmethod
from typing import Optional
import httpx

class LLMAdapter(ABC):
    @abstractmethod
    async def generate(self, prompt: str, model: str, **kwargs) -> str:
        pass

class OpenAIAdapter(LLMAdapter):
    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1"):
        self.api_key = api_key
        self.base_url = base_url

    async def generate(self, prompt: str, model: str = "gpt-4o", **kwargs) -> str:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    **kwargs
                },
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]

class ClaudeAdapter(LLMAdapter):
    def __init__(self, api_key: str, base_url: str = "https://api.anthropic.com"):
        self.api_key = api_key
        self.base_url = base_url

    async def generate(self, prompt: str, model: str = "claude-3-5-sonnet-20241022", **kwargs) -> str:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/v1/messages",
                headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01"},
                json={
                    "model": model,
                    "max_tokens": 4096,
                    "messages": [{"role": "user", "content": prompt}],
                    **kwargs
                },
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()["content"][0]["text"]

class ZhipuAdapter(LLMAdapter):
    def __init__(self, api_key: str, base_url: str = "https://open.bigmodel.cn/api/paas/v4"):
        self.api_key = api_key
        self.base_url = base_url

    async def generate(self, prompt: str, model: str = "glm-4", **kwargs) -> str:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    **kwargs
                },
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]

ADAPTERS = {
    "openai": OpenAIAdapter,
    "claude": ClaudeAdapter,
    "zhipu": ZhipuAdapter,
    # 可以继续添加 qwen, wenxin 等
}

def get_llm_adapter(provider: str, api_key: str, base_url: str = None) -> LLMAdapter:
    adapter_class = ADAPTERS.get(provider)
    if not adapter_class:
        raise ValueError(f"不支持的 LLM 提供商: {provider}")
    return adapter_class(api_key, base_url)
```

- [ ] **Step 2: 创建内容生成服务**

```python
# backend/app/services/llm/generator.py
from sqlalchemy.orm import Session
from app.models.llm import LLMConfig
from app.models.scene import Scene
from app.models.equipment import Equipment
from app.models.ai_model import AIModel
from app.services.llm.adapter import get_llm_adapter
import json

class ContentGenerator:
    def __init__(self, db: Session):
        self.db = db

    def get_default_config(self) -> LLMConfig:
        config = self.db.query(LLMConfig).filter(LLMConfig.is_default == True).first()
        if not config:
            config = self.db.query(LLMConfig).first()
        if not config:
            raise ValueError("请先配置 LLM")
        return config

    def build_prompt(self, project_id: str, chapter_path: str, scene_ids: list = None) -> str:
        # 获取场景相关数据
        scenes = self.db.query(Scene).filter(Scene.project_id == project_id).all() if scene_ids is None else \
                 self.db.query(Scene).filter(Scene.id.in_(scene_ids)).all()

        equipment = self.db.query(Equipment).filter(Equipment.project_id == project_id).all()
        ai_models = self.db.query(AIModel).filter(AIModel.project_id == project_id).all()

        # 根据章节路径构建提示词
        prompts = {
            "2.1.2.1": "请根据以下信息生成国内外现状分析...",
            "2.3": "请根据以下信息生成项目建设必要性...",
        }

        base_prompt = prompts.get(chapter_path, "请根据以下信息生成内容...")

        context = f"""
{base_prompt}

项目场景信息:
{chr(10).join([f"- {s.name}: {s.description}" for s in scenes])}

相关设备:
{chr(10).join([f"- {e.name}: {e.type}" for e in equipment])}

相关AI模型:
{chr(10).join([f"- {m.name}: {m.model_type}" for m in ai_models])}
"""
        return context

    async def generate(self, project_id: str, chapter_path: str, config_id: str = None, scene_ids: list = None) -> str:
        if config_id:
            config = self.db.query(LLMConfig).filter(LLMConfig.id == config_id).first()
        else:
            config = self.get_default_config()

        adapter = get_llm_adapter(config.provider, config.api_key, config.base_url)
        prompt = self.build_prompt(project_id, chapter_path, scene_ids)

        return await adapter.generate(prompt, config.model)
```

- [ ] **Step 3: 更新内容 API 添加生成功能**

```python
# backend/app/api/content.py 添加
from app.services.llm.generator import ContentGenerator

@router.post("/generate")
async def generate_content(
    project_id: UUID,
    chapter_path: str,
    config_id: UUID = None,
    scene_ids: list = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    generator = ContentGenerator(db)
    try:
        content = await generator.generate(str(project_id), chapter_path, str(config_id) if config_id else None, scene_ids)
        return {"content": content}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
```

- [ ] **Step 4: Commit**

```bash
git add app/services/llm/ app/api/content.py
git commit -m "feat: 添加 LLM 内容生成服务"
```

---

## Chunk 3: 内容润色

### 3.1 创建润色服务

**文件:**
- 修改: `backend/app/api/content.py`

- [ ] **Step 1: 添加润色 API**

```python
@router.post("/polish")
async def polish_content(
    content: str,
    config_id: UUID = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    generator = ContentGenerator(db)
    try:
        prompt = f"请润色以下内容，使其更加专业流畅:\n\n{content}"
        result = await generator.generate(None, None, str(config_id) if config_id else None)
        return {"content": result}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
```

- [ ] **Step 2: Commit**

```bash
git add app/api/content.py
git commit -m "feat: 添加内容润色功能"
```

---

## 实施完成检查清单

- [ ] LLM 配置模型
- [ ] LLM 配置管理 API
- [ ] LLM 适配器 (OpenAI, Claude, 智谱)
- [ ] 内容生成服务
- [ ] 内容润色功能
- [ ] 所有代码提交
