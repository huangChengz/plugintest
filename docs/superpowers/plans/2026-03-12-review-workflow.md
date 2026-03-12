# 实施计划 4: 审核工作流

> **目标**: 实现审核管理、内容版本管理、引用管理

**架构**: FastAPI + SQLAlchemy

**技术栈**: FastAPI, SQLAlchemy

---

## Chunk 1: 审核管理 API

### 1.1 创建审核记录模型和 API

**文件:**
- 创建: `backend/app/models/review.py`
- 创建: `backend/app/schemas/review.py`
- 创建: `backend/app/api/reviews.py`

- [ ] **Step 1: 创建审核记录模型**

```python
# backend/app/models/review.py
from sqlalchemy import Column, String, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin

class ReviewRecord(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "review_records"

    target_type = Column(String(50), nullable=False)  # scene, equipment, data, ai_model, rd_project, custom_software
    target_id = Column(UUID(as_uuid=True), nullable=False)
    reviewer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    status = Column(String(50), nullable=False)  # approved, rejected
    comment = Column(Text, nullable=True)  # 驳回原因

    reviewer = relationship("User")
```

- [ ] **Step 2: 创建审核 Schema**

```python
# backend/app/schemas/review.py
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class ReviewCreate(BaseModel):
    target_type: str
    target_id: UUID
    status: str  # approved, rejected
    comment: Optional[str] = None

class ReviewResponse(BaseModel):
    id: UUID
    target_type: str
    target_id: UUID
    reviewer_id: UUID
    status: str
    comment: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
```

- [ ] **Step 3: 创建审核 API**

```python
# backend/app/api/reviews.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.review import ReviewRecord
from app.models.scene import Scene
from app.models.equipment import Equipment
from app.models.data import Data
from app.models.ai_model import AIModel
from app.models.rd_project import RDProject
from app.models.custom_software import CustomSoftware
from app.schemas.review import ReviewCreate, ReviewResponse
from app.api.auth import get_current_user

router = APIRouter()

MODELS = {
    "scene": Scene,
    "equipment": Equipment,
    "data": Data,
    "ai_model": AIModel,
    "rd_project": RDProject,
    "custom_software": CustomSoftware
}

@router.get("", response_model=List[ReviewResponse])
def list_reviews(skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in ["superadmin", "organization"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权限")
    return db.query(ReviewRecord).order_by(ReviewRecord.created_at.desc()).offset(skip).limit(limit).all()

@router.post("", response_model=ReviewResponse)
def create_review(review: ReviewCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in ["superadmin", "organization"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权限")

    # 检查目标是否存在
    model = MODELS.get(review.target_type)
    if not model:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="无效的审核对象类型")

    target = db.query(model).filter(model.id == review.target_id).first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="审核对象不存在")

    if target.status != "submitted":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="只有已提交状态可以审核")

    # 创建审核记录
    db_review = ReviewRecord(
        target_type=review.target_type,
        target_id=review.target_id,
        reviewer_id=current_user.id,
        status=review.status,
        comment=review.comment
    )
    db.add(db_review)

    # 更新目标状态
    if review.status == "approved":
        target.status = "approved"
    else:
        target.status = "rejected"

    db.commit()
    db.refresh(db_review)
    return db_review

@router.get("/{target_type}/{target_id}/history", response_model=List[ReviewResponse])
def get_review_history(target_type: str, target_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(ReviewRecord).filter(
        ReviewRecord.target_type == target_type,
        ReviewRecord.target_id == target_id
    ).order_by(ReviewRecord.created_at.desc()).all()
```

- [ ] **Step 4: 注册路由**

```python
# backend/app/api/router.py
from app.api import reviews
api_router.include_router(reviews.router, prefix="/reviews", tags=["审核管理"])
```

- [ ] **Step 5: Commit**

```bash
git add app/models/review.py app/schemas/review.py app/api/reviews.py
git commit -m "feat: 添加审核管理 API"
```

---

## Chunk 2: 内容版本管理

### 2.1 创建内容版本模型和 API

**文件:**
- 创建: `backend/app/models/content.py`
- 创建: `backend/app/schemas/content.py`
- 创建: `backend/app/api/content.py`

- [ ] **Step 1: 创建内容版本模型**

```python
# backend/app/models/content.py
from sqlalchemy import Column, String, Text, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin

class ContentVersion(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "content_versions"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    chapter_path = Column(String(100), nullable=False)  # 如 "2.1.2.1.1"
    content = Column(Text, nullable=False)
    version = Column(Integer, nullable=False, default=1)
    source_type = Column(String(50), default="manual")  # manual, llm
    status = Column(String(50), default="draft")  # draft, confirmed
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    confirmed_at = Column(String(50), nullable=True)

    project = relationship("Project", back_populates="content_versions")
```

- [ ] **Step 2: 创建内容版本 Schema**

```python
# backend/app/schemas/content.py
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class ContentGenerate(BaseModel):
    project_id: UUID
    chapter_path: str
    llm_config_id: Optional[UUID] = None

class ContentUpdate(BaseModel):
    content: str

class ContentVersionResponse(BaseModel):
    id: UUID
    project_id: UUID
    chapter_path: str
    content: str
    version: int
    source_type: str
    status: str
    created_by: UUID
    created_at: datetime
    confirmed_at: Optional[str]

    class Config:
        from_attributes = True
```

- [ ] **Step 3: 创建内容版本 API**

```python
# backend/app/api/content.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.content import ContentVersion
from app.schemas.content import ContentGenerate, ContentUpdate, ContentVersionResponse
from app.api.auth import get_current_user

router = APIRouter()

@router.get("/{project_id}/{chapter_path}/versions", response_model=List[ContentVersionResponse])
def list_content_versions(project_id: UUID, chapter_path: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(ContentVersion).filter(
        ContentVersion.project_id == project_id,
        ContentVersion.chapter_path == chapter_path
    ).order_by(ContentVersion.version.desc()).all()

@router.post("/{project_id}/{chapter_path}/confirm")
def confirm_content_version(project_id: UUID, chapter_path: str, version_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    version = db.query(ContentVersion).filter(ContentVersion.id == version_id).first()
    if not version:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="版本不存在")

    version.status = "confirmed"
    version.confirmed_at = datetime.utcnow().isoformat()

    # 将其他版本标记为非确认
    db.query(ContentVersion).filter(
        ContentVersion.project_id == project_id,
        ContentVersion.chapter_path == chapter_path,
        ContentVersion.id != version_id
    ).update({"status": "draft"})

    db.commit()
    return {"message": "确认成功"}

@router.post("/save")
def save_content_version(data: ContentUpdate, project_id: UUID, chapter_path: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # 获取最大版本号
    max_version = db.query(ContentVersion).filter(
        ContentVersion.project_id == project_id,
        ContentVersion.chapter_path == chapter_path
    ).count()

    version = ContentVersion(
        project_id=project_id,
        chapter_path=chapter_path,
        content=data.content,
        version=max_version + 1,
        source_type="manual",
        status="draft",
        created_by=current_user.id
    )
    db.add(version)
    db.commit()
    db.refresh(version)
    return version
```

- [ ] **Step 4: 注册路由**

```python
# backend/app/api/router.py
from app.api import content
api_router.include_router(content.router, prefix="/content", tags=["内容管理"])
```

- [ ] **Step 5: Commit**

```bash
git add app/models/content.py app/schemas/content.py app/api/content.py
git commit -m "feat: 添加内容版本管理 API"
```

---

## Chunk 3: 引用管理

### 3.1 创建引用模型和 API

**文件:**
- 创建: `backend/app/models/reference.py`
- 创建: `backend/app/schemas/reference.py`
- 创建: `backend/app/api/references.py`

- [ ] **Step 1: 创建引用模型**

```python
# backend/app/models/reference.py
from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import Base, TimestampMixin, UUIDMixin

class Reference(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "references"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    chapter_path = Column(String(100), nullable=False)
    target_type = Column(String(50), nullable=False)  # scene, equipment, data, ai_model, rd_project, custom_software
    target_id = Column(UUID(as_uuid=True), nullable=False)
    reference_role = Column(String(50), default="core")  # core, background, budget
```

- [ ] **Step 2: 创建引用 Schema 和 API**

```python
# backend/app/schemas/reference.py
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class ReferenceCreate(BaseModel):
    project_id: UUID
    chapter_path: str
    target_type: str
    target_id: UUID
    reference_role: str = "core"

class ReferenceResponse(BaseModel):
    id: UUID
    project_id: UUID
    chapter_path: str
    target_type: str
    target_id: UUID
    reference_role: str
    created_at: datetime

    class Config:
        from_attributes = True
```

```python
# backend/app/api/references.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.reference import Reference
from app.schemas.reference import ReferenceCreate, ReferenceResponse
from app.api.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[ReferenceResponse])
def list_references(project_id: UUID, chapter_path: str = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Reference).filter(Reference.project_id == project_id)
    if chapter_path:
        query = query.filter(Reference.chapter_path == chapter_path)
    return query.all()

@router.post("", response_model=ReferenceResponse)
def create_reference(ref: ReferenceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_ref = Reference(**ref.model_dump())
    db.add(db_ref)
    db.commit()
    db.refresh(db_ref)
    return db_ref

@router.delete("/{ref_id}")
def delete_reference(ref_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    ref = db.query(Reference).filter(Reference.id == ref_id).first()
    if not ref:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="引用不存在")
    db.delete(ref)
    db.commit()
    return {"message": "删除成功"}
```

- [ ] **Step 3: 注册路由**

```python
# backend/app/api/router.py
from app.api import references
api_router.include_router(references.router, prefix="/references", tags=["引用管理"])
```

- [ ] **Step 4: Commit**

```bash
git add app/models/reference.py app/schemas/reference.py app/api/references.py
git commit -m "feat: 添加引用管理 API"
```

---

## 实施完成检查清单

- [ ] 审核记录模型
- [ ] 审核管理 API
- [ ] 内容版本模型
- [ ] 内容版本管理 API
- [ ] 引用模型
- [ ] 引用管理 API
- [ ] 所有代码提交
