# 实施计划 3: 数据采集模块 - 场景/设备/数据/AI模型/研发项目管理

> **目标**: 实现场景、设备、数据、AI模型、研发项目、定制软件的 CRUD API

**架构**: FastAPI + SQLAlchemy，采用服务层模式

**技术栈**: FastAPI, SQLAlchemy, Pydantic

---

## Chunk 1: 场景管理 API

### 1.1 创建场景模型和 API

**文件:**
- 创建: `backend/app/models/scene.py` (更新)
- 创建: `backend/app/schemas/scene.py`
- 创建: `backend/app/api/scenes.py`

- [ ] **Step 1: 创建场景模型**

在 `backend/app/models/` 创建 scene.py:

```python
# backend/app/models/scene.py
from sqlalchemy import Column, String, Text, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin

class Scene(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "scenes"

    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    species_id = Column(UUID(as_uuid=True), ForeignKey("species.id"), nullable=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)  # 对文本生成很重要
    output_type = Column(String(255), nullable=True)  # 科研产出/成果类型
    data_output = Column(String(255), nullable=True)  # 科研产出-数据产出
    data_type = Column(String(255), nullable=True)
    data_volume_tb = Column(Numeric(10, 2), nullable=True)
    file_size_desc = Column(String(500), nullable=True)
    data_output_desc = Column(Text, nullable=True)
    status = Column(String(50), default="draft")  # draft, submitted, approved, rejected
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    project = relationship("Project", back_populates="scenes")
    species = relationship("Species", back_populates="scenes")
    equipment = relationship("Equipment", back_populates="scene")
    rd_projects = relationship("RDProject", back_populates="scene")
```

- [ ] **Step 2: 创建场景 Schema**

```python
# backend/app/schemas/scene.py
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from decimal import Decimal
from datetime import datetime

class SceneBase(BaseModel):
    name: str
    description: Optional[str] = None
    output_type: Optional[str] = None
    data_output: Optional[str] = None
    data_type: Optional[str] = None
    data_volume_tb: Optional[Decimal] = None
    file_size_desc: Optional[str] = None
    data_output_desc: Optional[str] = None

class SceneCreate(SceneBase):
    species_id: Optional[UUID] = None

class SceneUpdate(SceneBase):
    species_id: Optional[UUID] = None
    status: Optional[str] = None

class SceneResponse(SceneBase):
    id: UUID
    project_id: UUID
    species_id: Optional[UUID]
    status: str
    created_by: Optional[UUID]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

- [ ] **Step 3: 创建场景 API**

```python
# backend/app/api/scenes.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.scene import Scene
from app.schemas.scene import SceneCreate, SceneUpdate, SceneResponse
from app.api.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[SceneResponse])
def list_scenes(project_id: UUID, skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Scene).filter(Scene.project_id == project_id).offset(skip).limit(limit).all()

@router.post("", response_model=SceneResponse)
def create_scene(project_id: UUID, scene: SceneCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_scene = Scene(
        project_id=project_id,
        name=scene.name,
        description=scene.description,
        species_id=scene.species_id,
        output_type=scene.output_type,
        data_output=scene.data_output,
        data_type=scene.data_type,
        data_volume_tb=scene.data_volume_tb,
        file_size_desc=scene.file_size_desc,
        data_output_desc=scene.data_output_desc,
        created_by=current_user.id
    )
    db.add(db_scene)
    db.commit()
    db.refresh(db_scene)
    return db_scene

@router.get("/{scene_id}", response_model=SceneResponse)
def get_scene(scene_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not scene:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="场景不存在")
    return scene

@router.put("/{scene_id}", response_model=SceneResponse)
def update_scene(scene_id: UUID, scene: SceneUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not db_scene:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="场景不存在")

    for key, value in scene.model_dump(exclude_unset=True).items():
        setattr(db_scene, key, value)

    db.commit()
    db.refresh(db_scene)
    return db_scene

@router.delete("/{scene_id}")
def delete_scene(scene_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not scene:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="场景不存在")
    db.delete(scene)
    db.commit()
    return {"message": "删除成功"}

@router.post("/{scene_id}/submit")
def submit_scene(scene_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not scene:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="场景不存在")
    if scene.status != "draft":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="只有草稿状态可以提交")
    scene.status = "submitted"
    db.commit()
    return {"message": "提交成功"}
```

- [ ] **Step 4: 注册路由**

```python
# backend/app/api/router.py
from app.api import scenes
api_router.include_router(scenes.router, prefix="/scenes", tags=["场景管理"])
```

- [ ] **Step 5: Commit**

```bash
git add app/models/scene.py app/schemas/scene.py app/api/scenes.py
git commit -m "feat: 添加场景管理 API"
```

---

## Chunk 2: 设备管理 API

### 2.1 创建设备 Schema 和 API

**文件:**
- 创建: `backend/app/schemas/equipment.py`
- 创建: `backend/app/api/equipment.py`

- [ ] **Step 1: 创建设备 Schema**

```python
# backend/app/schemas/equipment.py
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from decimal import Decimal
from datetime import date, datetime

class EquipmentBase(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    importance_level: Optional[str] = None
    procurement_method: Optional[str] = None
    usage_plan: Optional[str] = None
    unit_price: Optional[Decimal] = None
    total_price: Optional[Decimal] = None
    supplier: Optional[str] = None
    is_imported: Optional[bool] = None
    need_quote_seal: Optional[bool] = None
    origin_type: Optional[str] = None
    supplier_1: Optional[str] = None
    supplier_2: Optional[str] = None
    supplier_3: Optional[str] = None
    selected_supplier: Optional[str] = None
    plan_usage_value: Optional[Decimal] = None
    plan_usage_unit: Optional[str] = None
    plan_usage_desc: Optional[str] = None
    necessity_desc: Optional[str] = None
    purchase_time: Optional[date] = None
    deployment_time: Optional[date] = None
    data_output_type: Optional[str] = None

class EquipmentCreate(EquipmentBase):
    name: str
    scene_id: Optional[UUID] = None

class EquipmentUpdate(EquipmentBase):
    scene_id: Optional[UUID] = None
    status: Optional[str] = None

class EquipmentResponse(EquipmentBase):
    id: UUID
    project_id: UUID
    scene_id: Optional[UUID]
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

- [ ] **Step 2: 创建设备 API**

```python
# backend/app/api/equipment.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.equipment import Equipment
from app.schemas.equipment import EquipmentCreate, EquipmentUpdate, EquipmentResponse
from app.api.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[EquipmentResponse])
def list_equipment(project_id: UUID, scene_id: UUID = None, skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Equipment).filter(Equipment.project_id == project_id)
    if scene_id:
        query = query.filter(Equipment.scene_id == scene_id)
    return query.offset(skip).limit(limit).all()

@router.post("", response_model=EquipmentResponse)
def create_equipment(project_id: UUID, equipment: EquipmentCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_equipment = Equipment(
        project_id=project_id,
        scene_id=equipment.scene_id,
        name=equipment.name,
        type=equipment.type,
        importance_level=equipment.importance_level,
        procurement_method=equipment.procurement_method,
        usage_plan=equipment.usage_plan,
        unit_price=equipment.unit_price,
        total_price=equipment.total_price,
        supplier=equipment.supplier,
        is_imported=equipment.is_imported,
        need_quote_seal=equipment.need_quote_seal,
        origin_type=equipment.origin_type,
        supplier_1=equipment.supplier_1,
        supplier_2=equipment.supplier_2,
        supplier_3=equipment.supplier_3,
        selected_supplier=equipment.selected_supplier,
        plan_usage_value=equipment.plan_usage_value,
        plan_usage_unit=equipment.plan_usage_unit,
        plan_usage_desc=equipment.plan_usage_desc,
        necessity_desc=equipment.necessity_desc,
        purchase_time=equipment.purchase_time,
        deployment_time=equipment.deployment_time,
        data_output_type=equipment.data_output_type
    )
    db.add(db_equipment)
    db.commit()
    db.refresh(db_equipment)
    return db_equipment

@router.get("/{equipment_id}", response_model=EquipmentResponse)
def get_equipment(equipment_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")
    return equipment

@router.put("/{equipment_id}", response_model=EquipmentResponse)
def update_equipment(equipment_id: UUID, equipment: EquipmentUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not db_equipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")

    for key, value in equipment.model_dump(exclude_unset=True).items():
        setattr(db_equipment, key, value)

    db.commit()
    db.refresh(db_equipment)
    return db_equipment

@router.delete("/{equipment_id}")
def delete_equipment(equipment_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")
    db.delete(equipment)
    db.commit()
    return {"message": "删除成功"}

@router.post("/{equipment_id}/submit")
def submit_equipment(equipment_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")
    if equipment.status != "draft":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="只有草稿状态可以提交")
    equipment.status = "submitted"
    db.commit()
    return {"message": "提交成功"}
```

- [ ] **Step 3: 注册路由**

```python
# backend/app/api/router.py
from app.api import equipment
api_router.include_router(equipment.router, prefix="/equipment", tags=["设备管理"])
```

- [ ] **Step 4: Commit**

```bash
git add app/schemas/equipment.py app/api/equipment.py
git commit -m "feat: 添加设备管理 API"
```

---

## Chunk 3: 数据管理 API

### 3.1 创建数据 Schema 和 API

**文件:**
- 创建: `backend/app/schemas/data.py`
- 创建: `backend/app/api/data.py`

- [ ] **Step 1: 创建数据 Schema**

```python
# backend/app/schemas/data.py
from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from decimal import Decimal
from datetime import datetime

class DataBase(BaseModel):
    name: Optional[str] = None
    data_type: Optional[str] = None
    other_type: Optional[str] = None
    data_volume: Optional[Decimal] = None
    access_permission: Optional[str] = None
    is_shared: Optional[bool] = None
    source_equipment_ids: Optional[List[UUID]] = None
    scene_ids: Optional[List[UUID]] = None
    description: Optional[str] = None
    processing_fee: Optional[Decimal] = None
    calc_cycle_unit: Optional[str] = None
    calc_cycle_value: Optional[Decimal] = None
    calc_total_days: Optional[str] = None
    source_cycle_month: Optional[str] = None
    cycle_data_volume_gb: Optional[Decimal] = None
    need_purchase: Optional[bool] = None
    purchase_cost: Optional[Decimal] = None
    processing_cost: Optional[Decimal] = None

class DataCreate(DataBase):
    name: str

class DataUpdate(DataBase):
    status: Optional[str] = None

class DataResponse(DataBase):
    id: UUID
    project_id: UUID
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

- [ ] **Step 2: 创建数据 API**

```python
# backend/app/api/data.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.data import Data
from app.schemas.data import DataCreate, DataUpdate, DataResponse
from app.api.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[DataResponse])
def list_data(project_id: UUID, skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Data).filter(Data.project_id == project_id).offset(skip).limit(limit).all()

@router.post("", response_model=DataResponse)
def create_data(project_id: UUID, data: DataCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_data = Data(project_id=project_id, **data.model_dump())
    db.add(db_data)
    db.commit()
    db.refresh(db_data)
    return db_data

@router.get("/{data_id}", response_model=DataResponse)
def get_data(data_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    data = db.query(Data).filter(Data.id == data_id).first()
    if not data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据不存在")
    return data

@router.put("/{data_id}", response_model=DataResponse)
def update_data(data_id: UUID, data: DataUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_data = db.query(Data).filter(Data.id == data_id).first()
    if not db_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据不存在")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(db_data, key, value)

    db.commit()
    db.refresh(db_data)
    return db_data

@router.delete("/{data_id}")
def delete_data(data_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    data = db.query(Data).filter(Data.id == data_id).first()
    if not data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据不存在")
    db.delete(data)
    db.commit()
    return {"message": "删除成功"}

@router.post("/{data_id}/submit")
def submit_data(data_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    data = db.query(Data).filter(Data.id == data_id).first()
    if not data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据不存在")
    if data.status != "draft":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="只有草稿状态可以提交")
    data.status = "submitted"
    db.commit()
    return {"message": "提交成功"}
```

- [ ] **Step 3: 注册路由**

```python
# backend/app/api/router.py
from app.api import data
api_router.include_router(data.router, prefix="/data", tags=["数据管理"])
```

- [ ] **Step 4: Commit**

```bash
git add app/schemas/data.py app/api/data.py
git commit -feat: 添加数据管理 API"
```

---

## Chunk 4: AI模型/研发项目/定制软件 API

### 4.1 创建 AI模型 Schema 和 API

**文件:**
- 创建: `backend/app/schemas/ai_model.py`
- 创建: `backend/app/api/ai_models.py`

- [ ] **Step 1: 创建 Schema**

```python
# backend/app/schemas/ai_model.py
from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from decimal import Decimal
from datetime import datetime

class AIModelBase(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    model_type: Optional[str] = None
    scale: Optional[str] = None
    parameters: Optional[str] = None
    function_type: Optional[str] = None
    scene_ids: Optional[List[UUID]] = None
    data_ids: Optional[List[UUID]] = None
    equipment_ids: Optional[List[UUID]] = None
    total_cost: Optional[Decimal] = None

class AIModelCreate(AIModelBase):
    name: str

class AIModelUpdate(AIModelBase):
    status: Optional[str] = None

class AIModelResponse(AIModelBase):
    id: UUID
    project_id: UUID
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

- [ ] **Step 2: 创建 API**

```python
# backend/app/api/ai_models.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.ai_model import AIModel
from app.schemas.ai_model import AIModelCreate, AIModelUpdate, AIModelResponse
from app.api.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[AIModelResponse])
def list_ai_models(project_id: UUID, skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(AIModel).filter(AIModel.project_id == project_id).offset(skip).limit(limit).all()

@router.post("", response_model=AIModelResponse)
def create_ai_model(project_id: UUID, model: AIModelCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_model = AIModel(project_id=project_id, **model.model_dump())
    db.add(db_model)
    db.commit()
    db.refresh(db_model)
    return db_model

@router.get("/{model_id}", response_model=AIModelResponse)
def get_ai_model(model_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    model = db.query(AIModel).filter(AIModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI模型不存在")
    return model

@router.put("/{model_id}", response_model=AIModelResponse)
def update_ai_model(model_id: UUID, model: AIModelUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_model = db.query(AIModel).filter(AIModel.id == model_id).first()
    if not db_model:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI模型不存在")

    for key, value in model.model_dump(exclude_unset=True).items():
        setattr(db_model, key, value)

    db.commit()
    db.refresh(db_model)
    return db_model

@router.delete("/{model_id}")
def delete_ai_model(model_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    model = db.query(AIModel).filter(AIModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI模型不存在")
    db.delete(model)
    db.commit()
    return {"message": "删除成功"}

@router.post("/{model_id}/submit")
def submit_ai_model(model_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    model = db.query(AIModel).filter(AIModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI模型不存在")
    if model.status != "draft":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="只有草稿状态可以提交")
    model.status = "submitted"
    db.commit()
    return {"message": "提交成功"}
```

- [ ] **Step 3: 创建研发项目 Schema 和 API**

```python
# backend/app/schemas/rd_project.py
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from decimal import Decimal
from datetime import datetime

class RDProjectBase(BaseModel):
    name: Optional[str] = None
    direction: Optional[str] = None
    content: Optional[str] = None
    expected_output: Optional[str] = None
    estimated_cost: Optional[Decimal] = None

class RDProjectCreate(RDProjectBase):
    name: str
    scene_id: Optional[UUID] = None

class RDProjectUpdate(RDProjectBase):
    scene_id: Optional[UUID] = None
    status: Optional[str] = None

class RDProjectResponse(RDProjectBase):
    id: UUID
    project_id: UUID
    scene_id: Optional[UUID]
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

```python
# backend/app/api/rd_projects.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.rd_project import RDProject
from app.schemas.rd_project import RDProjectCreate, RDProjectUpdate, RDProjectResponse
from app.api.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[RDProjectResponse])
def list_rd_projects(project_id: UUID, scene_id: UUID = None, skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(RDProject).filter(RDProject.project_id == project_id)
    if scene_id:
        query = query.filter(RDProject.scene_id == scene_id)
    return query.offset(skip).limit(limit).all()

@router.post("", response_model=RDProjectResponse)
def create_rd_project(project_id: UUID, project: RDProjectCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_project = RDProject(project_id=project_id, scene_id=project.scene_id, **project.model_dump(exclude={"scene_id"}))
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@router.get("/{project_id}", response_model=RDProjectResponse)
def get_rd_project(project_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.query(RDProject).filter(RDProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="研发项目不存在")
    return project

@router.put("/{project_id}", response_model=RDProjectResponse)
def update_rd_project(project_id: UUID, project: RDProjectUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_project = db.query(RDProject).filter(RDProject.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="研发项目不存在")

    for key, value in project.model_dump(exclude_unset=True).items():
        setattr(db_project, key, value)

    db.commit()
    db.refresh(db_project)
    return db_project

@router.delete("/{project_id}")
def delete_rd_project(project_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.query(RDProject).filter(RDProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="研发项目不存在")
    db.delete(project)
    db.commit()
    return {"message": "删除成功"}

@router.post("/{project_id}/submit")
def submit_rd_project(project_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.query(RDProject).filter(RDProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="研发项目不存在")
    if project.status != "draft":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="只有草稿状态可以提交")
    project.status = "submitted"
    db.commit()
    return {"message": "提交成功"}
```

- [ ] **Step 4: 创建定制软件 Schema 和 API**

```python
# backend/app/schemas/custom_software.py
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from decimal import Decimal
from datetime import datetime

class CustomSoftwareBase(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    development_type: Optional[str] = None
    estimated_cost: Optional[Decimal] = None

class CustomSoftwareCreate(CustomSoftwareBase):
    name: str

class CustomSoftwareUpdate(CustomSoftwareBase):
    status: Optional[str] = None

class CustomSoftwareResponse(CustomSoftwareBase):
    id: UUID
    project_id: UUID
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

```python
# backend/app/api/custom_software.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.custom_software import CustomSoftware
from app.schemas.custom_software import CustomSoftwareCreate, CustomSoftwareUpdate, CustomSoftwareResponse
from app.api.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[CustomSoftwareResponse])
def list_custom_software(project_id: UUID, skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(CustomSoftware).filter(CustomSoftware.project_id == project_id).offset(skip).limit(limit).all()

@router.post("", response_model=CustomSoftwareResponse)
def create_custom_software(project_id: UUID, software: CustomSoftwareCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_software = CustomSoftware(project_id=project_id, **software.model_dump())
    db.add(db_software)
    db.commit()
    db.refresh(db_software)
    return db_software

@router.get("/{software_id}", response_model=CustomSoftwareResponse)
def get_custom_software(software_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    software = db.query(CustomSoftware).filter(CustomSoftware.id == software_id).first()
    if not software:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="定制软件不存在")
    return software

@router.put("/{software_id}", response_model=CustomSoftwareResponse)
def update_custom_software(software_id: UUID, software: CustomSoftwareUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_software = db.query(CustomSoftware).filter(CustomSoftware.id == software_id).first()
    if not db_software:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="定制软件不存在")

    for key, value in software.model_dump(exclude_unset=True).items():
        setattr(db_software, key, value)

    db.commit()
    db.refresh(db_software)
    return db_software

@router.delete("/{software_id}")
def delete_custom_software(software_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    software = db.query(CustomSoftware).filter(CustomSoftware.id == software_id).first()
    if not software:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="定制软件不存在")
    db.delete(software)
    db.commit()
    return {"message": "删除成功"}

@router.post("/{software_id}/submit")
def submit_custom_software(software_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    software = db.query(CustomSoftware).filter(CustomSoftware.id == software_id).first()
    if not software:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="定制软件不存在")
    if software.status != "draft":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="只有草稿状态可以提交")
    software.status = "submitted"
    db.commit()
    return {"message": "提交成功"}
```

- [ ] **Step 5: 注册所有路由**

```python
# backend/app/api/router.py
from app.api import ai_models, rd_projects, custom_software
api_router.include_router(ai_models.router, prefix="/ai-models", tags=["AI模型"])
api_router.include_router(rd_projects.router, prefix="/rd-projects", tags=["研发项目"])
api_router.include_router(custom_software.router, prefix="/custom-software", tags=["定制软件"])
```

- [ ] **Step 6: Commit**

```bash
git add app/schemas/ app/api/
git commit -m "feat: 添加AI模型/研发项目/定制软件管理 API"
```

---

## 实施完成检查清单

- [ ] 场景 CRUD API
- [ ] 设备 CRUD API
- [ ] 数据 CRUD API
- [ ] AI模型 CRUD API
- [ ] 研发项目 CRUD API
- [ ] 定制软件 CRUD API
- [ ] 提交审核功能
- [ ] 所有代码提交
