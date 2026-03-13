from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from decimal import Decimal


class CustomSoftwareBase(BaseModel):
    name: str  # 软件名称
    software_type: Optional[str] = None  # 软件类型
    description: Optional[str] = None  # 功能描述
    estimated_cost: Optional[Decimal] = None  # 预估费用


class CustomSoftwareCreate(CustomSoftwareBase):
    project_id: UUID
    related_scene_ids: Optional[List[UUID]] = []  # 关联场景


class CustomSoftwareUpdate(BaseModel):
    name: Optional[str] = None
    software_type: Optional[str] = None
    description: Optional[str] = None
    estimated_cost: Optional[Decimal] = None
    related_scene_ids: Optional[List[UUID]] = None


class CustomSoftwareResponse(CustomSoftwareBase):
    id: UUID
    project_id: UUID
    organization_id: UUID
    created_by: UUID

    class Config:
        from_attributes = True
