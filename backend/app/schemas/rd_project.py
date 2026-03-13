from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from decimal import Decimal


class RDProjectBase(BaseModel):
    name: str  # 项目名称
    research_direction: Optional[str] = None  # 研发方向
    research_content: Optional[str] = None  # 研发内容
    expected_result: Optional[str] = None  # 预期成果
    estimated_cost: Optional[Decimal] = None  # 预估费用


class RDProjectCreate(RDProjectBase):
    project_id: UUID
    related_scene_ids: Optional[List[UUID]] = []  # 关联场景


class RDProjectUpdate(BaseModel):
    name: Optional[str] = None
    research_direction: Optional[str] = None
    research_content: Optional[str] = None
    expected_result: Optional[str] = None
    estimated_cost: Optional[Decimal] = None
    related_scene_ids: Optional[List[UUID]] = None


class RDProjectResponse(RDProjectBase):
    id: UUID
    project_id: UUID
    organization_id: UUID
    created_by: UUID

    class Config:
        from_attributes = True
