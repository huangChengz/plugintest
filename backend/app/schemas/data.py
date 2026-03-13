from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from decimal import Decimal


class DataBase(BaseModel):
    name: str
    data_type: Optional[str] = None  # 数据类型
    other_data_type: Optional[str] = None  # 其他数据类型
    data_total: Optional[str] = None  # 数据总量
    access_permission: Optional[str] = None  # 访问权限
    is_shared_with_lab: Optional[bool] = False  # 是否与实验室共享
    description: Optional[str] = None  # 数据描述
    processing_fee: Optional[Decimal] = None  # 数据处理费（万元）
    compute_cycle_value: Optional[Decimal] = None  # 计算周期-数值
    compute_cycle_unit: Optional[str] = None  # 计算周期-单位
    compute_cycle_total_days: Optional[int] = None  # 计算周期-总计（天）
    source_cycle_months: Optional[int] = None  # 来源周期（月）
    cycle_data_gb: Optional[Decimal] = None  # 周期数据量（GB）
    needs_purchase: Optional[bool] = False  # 是否需要购买
    purchase_fee: Optional[Decimal] = None  # 购买费用
    processing_fee_detail: Optional[Decimal] = None  # 处理费用


class DataCreate(DataBase):
    project_id: UUID
    source_equipment_ids: Optional[List[UUID]] = []  # 来源设备（多选）
    related_scene_ids: Optional[List[UUID]] = []  # 关联场景（多选）


class DataUpdate(BaseModel):
    name: Optional[str] = None
    data_type: Optional[str] = None
    other_data_type: Optional[str] = None
    data_total: Optional[str] = None
    access_permission: Optional[str] = None
    is_shared_with_lab: Optional[bool] = None
    description: Optional[str] = None
    processing_fee: Optional[Decimal] = None
    compute_cycle_value: Optional[Decimal] = None
    compute_cycle_unit: Optional[str] = None
    compute_cycle_total_days: Optional[int] = None
    source_cycle_months: Optional[int] = None
    cycle_data_gb: Optional[Decimal] = None
    needs_purchase: Optional[bool] = None
    purchase_fee: Optional[Decimal] = None
    processing_fee_detail: Optional[Decimal] = None
    source_equipment_ids: Optional[List[UUID]] = None
    related_scene_ids: Optional[List[UUID]] = None


class DataResponse(DataBase):
    id: UUID
    project_id: UUID
    organization_id: UUID
    created_by: UUID

    class Config:
        from_attributes = True
