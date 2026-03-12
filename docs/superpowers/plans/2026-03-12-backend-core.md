# 实施计划 2: 后端核心功能 - 项目与育种种类管理

> **目标**: 实现项目管理、育种种类管理 API

**架构**: FastAPI + SQLAlchemy，采用服务层模式

**技术栈**: FastAPI, SQLAlchemy, Pydantic

---

## Chunk 1: 项目与育种种类模型

### 1.1 创建数据模型

**文件:**
- 创建: `backend/app/models/project.py`
- 创建: `backend/app/models/species.py`
- 创建: `backend/app/models/equipment.py`
- 创建: `backend/app/models/data.py`
- 创建: `backend/app/models/ai_model.py`
- 创建: `backend/app/models/rd_project.py`
- 创建: `backend/app/models/custom_software.py`

- [ ] **Step 1: 创建项目模型**

```python
# backend/app/models/project.py
from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin

class Project(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "projects"

    name = Column(String(255), nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    status = Column(String(50), default="draft")  # draft, in_progress, completed

    organization = relationship("Organization", back_populates="projects")
    creator = relationship("User")
    scenes = relationship("Scene", back_populates="project", cascade="all, delete-orphan")
```

- [ ] **Step 2: 创建育种种类模型**

```python
# backend/app/models/species.py
from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin

class Species(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "species"

    name = Column(String(255), nullable=False, unique=True)
    description = Column(Text, nullable=True)

    scenes = relationship("Scene", back_populates="species")
```

- [ ] **Step 3: 创建设备模型**

```python
# backend/app/models/equipment.py
from sqlalchemy import Column, String, Text, Numeric, Boolean, ForeignKey, Date
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin

class Equipment(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "equipment"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    scene_id = Column(UUID(as_uuid=True), ForeignKey("scenes.id"), nullable=True)
    name = Column(String(255), nullable=False)
    type = Column(String(100), nullable=True)  # storage, virtual, compute
    importance_level = Column(String(10), nullable=True)
    procurement_method = Column(String(100), nullable=True)
    usage_plan = Column(String(255), nullable=True)
    unit_price = Column(Numeric(15, 2), nullable=True)
    total_price = Column(Numeric(15, 2), nullable=True)
    supplier = Column(String(255), nullable=True)
    is_imported = Column(Boolean, default=False)
    need_quote_seal = Column(Boolean, default=False)
    origin_type = Column(String(50), nullable=True)  # domestic, imported
    supplier_1 = Column(String(255), nullable=True)
    supplier_2 = Column(String(255), nullable=True)
    supplier_3 = Column(String(255), nullable=True)
    selected_supplier = Column(String(255), nullable=True)
    plan_usage_value = Column(Numeric(10, 2), nullable=True)
    plan_usage_unit = Column(String(50), nullable=True)
    plan_usage_desc = Column(Text, nullable=True)
    necessity_desc = Column(Text, nullable=True)
    purchase_time = Column(Date, nullable=True)
    deployment_time = Column(Date, nullable=True)
    data_output_type = Column(String(100), nullable=True)
    status = Column(String(50), default="draft")  # draft, submitted, approved, rejected

    project = relationship("Project", back_populates="equipment")
    scene = relationship("Scene", back_populates="equipment")
```

- [ ] **Step 4: 创建数据模型**

```python
# backend/app/models/data.py
from sqlalchemy import Column, String, Text, Numeric, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin

class Data(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "data"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    name = Column(String(255), nullable=False)
    data_type = Column(String(100), nullable=True)
    other_type = Column(String(100), nullable=True)
    data_volume = Column(Numeric(15, 2), nullable=True)
    access_permission = Column(String(100), nullable=True)
    is_shared = Column(Boolean, default=False)
    source_equipment_ids = Column(ARRAY(UUID), nullable=True)
    scene_ids = Column(ARRAY(UUID), nullable=True)
    description = Column(Text, nullable=True)
    processing_fee = Column(Numeric(15, 2), nullable=True)
    calc_cycle_unit = Column(String(50), nullable=True)
    calc_cycle_value = Column(Numeric(10, 2), nullable=True)
    calc_total_days = Column(String(20), nullable=True)
    source_cycle_month = Column(String(20), nullable=True)
    cycle_data_volume_gb = Column(Numeric(15, 2), nullable=True)
    need_purchase = Column(Boolean, default=False)
    purchase_cost = Column(Numeric(15, 2), nullable=True)
    processing_cost = Column(Numeric(15, 2), nullable=True)
    status = Column(String(50), default="draft")

    project = relationship("Project", back_populates="data")
```

- [ ] **Step 5: 创建 AI 模型**

```python
# backend/app/models/ai_model.py
from sqlalchemy import Column, String, Text, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin

class AIModel(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "ai_models"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    model_type = Column(String(100), nullable=True)  # deep_learning, machine_learning, llm
    scale = Column(String(100), nullable=True)
    parameters = Column(String(100), nullable=True)
    function_type = Column(String(100), nullable=True)  # training, inference
    scene_ids = Column(ARRAY(UUID), nullable=True)
    data_ids = Column(ARRAY(UUID), nullable=True)
    equipment_ids = Column(ARRAY(UUID), nullable=True)
    total_cost = Column(Numeric(15, 2), nullable=True)
    status = Column(String(50), default="draft")

    project = relationship("Project", back_populates="ai_models")
```

- [ ] **Step 6: 创建研发项目模型**

```python
# backend/app/models/rd_project.py
from sqlalchemy import Column, String, Text, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin

class RDProject(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "rd_projects"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    scene_id = Column(UUID(as_uuid=True), ForeignKey("scenes.id"), nullable=True)
    name = Column(String(255), nullable=False)
    direction = Column(String(255), nullable=True)
    content = Column(Text, nullable=True)
    expected_output = Column(Text, nullable=True)
    estimated_cost = Column(Numeric(15, 2), nullable=True)
    status = Column(String(50), default="draft")

    project = relationship("Project", back_populates="rd_projects")
    scene = relationship("Scene", back_populates="rd_projects")
```

- [ ] **Step 7: 创建定制软件模型**

```python
# backend/app/models/custom_software.py
from sqlalchemy import Column, String, Text, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin

class CustomSoftware(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "custom_software"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    development_type = Column(String(100), nullable=True)
    estimated_cost = Column(Numeric(15, 2), nullable=True)
    status = Column(String(50), default="draft")

    project = relationship("Project", back_populates="custom_software")
```

- [ ] **Step 8: 更新项目模型添加关联**

在 project.py 中添加:
```python
    scenes = relationship("Scene", back_populates="project", cascade="all, delete-orphan")
    equipment = relationship("Equipment", back_populates="project", cascade="all, delete-orphan")
    data = relationship("Data", back_populates="project", cascade="all, delete-orphan")
    ai_models = relationship("AIModel", back_populates="project", cascade="all, delete-orphan")
    rd_projects = relationship("RDProject", back_populates="project", cascade="all, delete-orphan")
    custom_software = relationship("CustomSoftware", back_populates="project", cascade="all, delete-orphan")
```

- [ ] **Step 9: Commit**

```bash
git add app/models/
git commit -m "feat: 添加项目相关数据模型"
```

---

## Chunk 2: 项目 CRUD API

### 2.1 创建项目 API

**文件:**
- 创建: `backend/app/schemas/project.py`
- 创建: `backend/app/api/projects.py`

- [ ] **Step 1: 创建项目 Schema**

```python
# backend/app/schemas/project.py
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class ProjectBase(BaseModel):
    name: str

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None

class ProjectResponse(ProjectBase):
    id: UUID
    created_by: UUID
    organization_id: UUID
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

- [ ] **Step 2: 创建项目 API**

```python
# backend/app/api/projects.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.api.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[ProjectResponse])
def list_projects(skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Project)
    if current_user.role == "organization":
        query = query.filter(Project.organization_id == current_user.organization_id)
    elif current_user.role == "filler":
        query = query.filter(Project.created_by == current_user.id)
    return query.offset(skip).limit(limit).all()

@router.post("", response_model=ProjectResponse)
def create_project(project: ProjectCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_project = Project(
        name=project.name,
        created_by=current_user.id,
        organization_id=current_user.organization_id or current_user.id
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")
    return project

@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: UUID, project: ProjectUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")

    if project.name:
        db_project.name = project.name
    if project.status:
        db_project.status = project.status

    db.commit()
    db.refresh(db_project)
    return db_project

@router.delete("/{project_id}")
def delete_project(project_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")
    db.delete(db_project)
    db.commit()
    return {"message": "删除成功"}
```

- [ ] **Step 3: 注册路由**

```python
# backend/app/api/router.py
from app.api import projects
api_router.include_router(projects.router, prefix="/projects", tags=["项目管理"])
```

- [ ] **Step 4: Commit**

```bash
git add app/schemas/project.py app/api/projects.py
git commit -m "feat: 添加项目管理 API"
```

---

## Chunk 3: 育种种类 CRUD API

### 3.1 创建育种种类 API

**文件:**
- 创建: `backend/app/schemas/species.py`
- 创建: `backend/app/api/species.py`

- [ ] **Step 1: 创建 Schema**

```python
# backend/app/schemas/species.py
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class SpeciesBase(BaseModel):
    name: str
    description: Optional[str] = None

class SpeciesCreate(SpeciesBase):
    pass

class SpeciesUpdate(SpeciesBase):
    pass

class SpeciesResponse(SpeciesBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

- [ ] **Step 2: 创建 API**

```python
# backend/app/api/species.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.species import Species
from app.schemas.species import SpeciesCreate, SpeciesUpdate, SpeciesResponse
from app.api.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[SpeciesResponse])
def list_species(skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Species).offset(skip).limit(limit).all()

@router.post("", response_model=SpeciesResponse)
def create_species(species: SpeciesCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_species = Species(name=species.name, description=species.description)
    db.add(db_species)
    db.commit()
    db.refresh(db_species)
    return db_species

@router.get("/{species_id}", response_model=SpeciesResponse)
def get_species(species_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    species = db.query(Species).filter(Species.id == species_id).first()
    if not species:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="育种种类不存在")
    return species

@router.put("/{species_id}", response_model=SpeciesResponse)
def update_species(species_id: UUID, species: SpeciesUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_species = db.query(Species).filter(Species.id == species_id).first()
    if not db_species:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="育种种类不存在")

    if species.name:
        db_species.name = species.name
    if species.description is not None:
        db_species.description = species.description

    db.commit()
    db.refresh(db_species)
    return db_species

@router.delete("/{species_id}")
def delete_species(species_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_species = db.query(Species).filter(Species.id == species_id).first()
    if not db_species:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="育种种类不存在")
    db.delete(db_species)
    db.commit()
    return {"message": "删除成功"}
```

- [ ] **Step 3: 注册路由**

```python
# backend/app/api/router.py
from app.api import species
api_router.include_router(species.router, prefix="/species", tags=["育种种类"])
```

- [ ] **Step 4: Commit**

```bash
git add app/schemas/species.py app/api/species.py
git commit -m "feat: 添加育种种类管理 API"
```

---

## Chunk 4: 组织单位管理 API

### 4.1 创建组织单位 API

**文件:**
- 创建: `backend/app/schemas/organization.py`
- 创建: `backend/app/api/organizations.py`

- [ ] **Step 1: 创建 Schema 和 API**

```python
# backend/app/schemas/organization.py
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class OrganizationBase(BaseModel):
    name: str
    description: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None

class OrganizationCreate(OrganizationBase):
    pass

class OrganizationUpdate(OrganizationBase):
    status: Optional[str] = None

class OrganizationResponse(OrganizationBase):
    id: UUID
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

```python
# backend/app/api/organizations.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.organization import Organization
from app.schemas.organization import OrganizationCreate, OrganizationUpdate, OrganizationResponse
from app.api.auth import get_current_user, get_admin_user

router = APIRouter()

@router.get("", response_model=List[OrganizationResponse])
def list_organizations(skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    return db.query(Organization).offset(skip).limit(limit).all()

@router.post("", response_model=OrganizationResponse)
def create_organization(org: OrganizationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    db_org = Organization(
        name=org.name,
        description=org.description,
        contact_email=org.contact_email,
        contact_phone=org.contact_phone
    )
    db.add(db_org)
    db.commit()
    db.refresh(db_org)
    return db_org

@router.get("/{org_id}", response_model=OrganizationResponse)
def get_organization(org_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    org = db.query(Organization).filter(Organization.id == org_id).first()
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="组织单位不存在")
    return org

@router.put("/{org_id}", response_model=OrganizationResponse)
def update_organization(org_id: UUID, org: OrganizationUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    db_org = db.query(Organization).filter(Organization.id == org_id).first()
    if not db_org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="组织单位不存在")

    if org.name:
        db_org.name = org.name
    if org.description is not None:
        db_org.description = org.description
    if org.contact_email is not None:
        db_org.contact_email = org.contact_email
    if org.contact_phone is not None:
        db_org.contact_phone = org.contact_phone
    if org.status:
        db_org.status = org.status

    db.commit()
    db.refresh(db_org)
    return db_org

@router.delete("/{org_id}")
def delete_organization(org_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    db_org = db.query(Organization).filter(Organization.id == org_id).first()
    if not db_org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="组织单位不存在")
    db.delete(db_org)
    db.commit()
    return {"message": "删除成功"}
```

- [ ] **Step 2: 注册路由**

```python
# backend/app/api/router.py
from app.api import organizations
api_router.include_router(organizations.router, prefix="/organizations", tags=["组织单位"])
```

- [ ] **Step 3: Commit**

```bash
git add app/schemas/organization.py app/api/organizations.py
git commit -m "feat: 添加组织单位管理 API"
```

---

## 实施完成检查清单

- [ ] 项目数据模型
- [ ] 育种种类数据模型
- [ ] 设备/数据/AI模型/研发项目/定制软件数据模型
- [ ] 项目 CRUD API
- [ ] 育种种类 CRUD API
- [ ] 组织单位 CRUD API
- [ ] 所有代码提交
