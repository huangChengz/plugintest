from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from decimal import Decimal


class AIModelBase(BaseModel):
    model_config = {'protected_namespaces': ()}

    name: str
    description: Optional[str] = None
    model_type: Optional[str] = None  # 模型类型（深度学习、机器学习、llm）
    model_scale: Optional[str] = None  # 模型规模
    parameter_count: Optional[str] = None  # 参数量
    function_type: Optional[str] = None  # 功能类型（模型训练、推理）
    estimated_cost: Optional[Decimal] = None  # 预计总费用


class AIModelCreate(AIModelBase):
    project_id: UUID
    related_data_ids: Optional[List[UUID]] = []  # 关联数据
    related_scene_ids: Optional[List[UUID]] = []  # 关联场景


class AIModelUpdate(BaseModel):
    model_config = {'protected_namespaces': ()}

    name: Optional[str] = None
    description: Optional[str] = None
    model_type: Optional[str] = None
    model_scale: Optional[str] = None
    parameter_count: Optional[str] = None
    function_type: Optional[str] = None
    estimated_cost: Optional[Decimal] = None
    related_data_ids: Optional[List[UUID]] = None
    related_scene_ids: Optional[List[UUID]] = None


class AIModelResponse(AIModelBase):
    id: UUID
    project_id: UUID
    organization_id: UUID
    created_by: UUID

    class Config:
        from_attributes = True
