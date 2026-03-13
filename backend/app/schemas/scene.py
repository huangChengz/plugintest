from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from decimal import Decimal


class SceneBase(BaseModel):
    name: str
    description: Optional[str] = None
    research_output_type: Optional[str] = None  # 科研产出-成果类型
    research_output_data: Optional[str] = None  # 科研产出-数据产出
    data_type: Optional[str] = None  # 数据类型
    data_total_tb: Optional[Decimal] = None  # 数据总量（TB）
    file_size_description: Optional[str] = None  # 文件大小描述
    data_output_description: Optional[str] = None  # 数据产出说明


class SceneCreate(SceneBase):
    project_id: UUID


class SceneUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    research_output_type: Optional[str] = None
    research_output_data: Optional[str] = None
    data_type: Optional[str] = None
    data_total_tb: Optional[Decimal] = None
    file_size_description: Optional[str] = None
    data_output_description: Optional[str] = None


class SceneResponse(SceneBase):
    id: UUID
    project_id: UUID
    organization_id: UUID
    created_by: UUID

    class Config:
        from_attributes = True
