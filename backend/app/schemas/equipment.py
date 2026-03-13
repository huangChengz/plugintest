from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from decimal import Decimal
from datetime import date


class EquipmentBase(BaseModel):
    name: str
    equipment_type: Optional[str] = None  # 设备类型（存储、虚拟、计算等）
    key_rating: Optional[int] = 1  # 关键星级 1-5
    procurement_method: Optional[str] = None  # 采购方式
    usage_plan: Optional[str] = None  # 使用计划情况
    unit_price: Optional[Decimal] = None  # 单价
    total_price: Optional[Decimal] = None  # 总价
    supplier: Optional[str] = None  # 供应商
    is_imported: Optional[bool] = False  # 是否进口
    needs_quote_seal: Optional[bool] = False  # 是否需要报价盖章
    origin_type: Optional[str] = None  # 国产or进口
    supplier_1: Optional[str] = None  # 供应商1
    supplier_2: Optional[str] = None  # 供应商2
    supplier_3: Optional[str] = None  # 供应商3
    final_supplier: Optional[str] = None  # 最终选择供应商
    plan_usage_value: Optional[Decimal] = None  # 计划使用-数值
    plan_usage_unit: Optional[str] = None  # 计划使用-单位
    plan_usage_description: Optional[str] = None  # 计划使用-说明
    necessity_match_description: Optional[str] = None  # 必要性与匹配性说明
    planned_purchase_date: Optional[date] = None  # 计划购置时间
    planned_use_date: Optional[date] = None  # 计划投用时间
    data_output_type: Optional[str] = None  # 数据输出类型


class EquipmentCreate(EquipmentBase):
    project_id: UUID
    scene_id: Optional[UUID] = None  # 关联场景


class EquipmentUpdate(BaseModel):
    name: Optional[str] = None
    equipment_type: Optional[str] = None
    key_rating: Optional[int] = None
    procurement_method: Optional[str] = None
    usage_plan: Optional[str] = None
    unit_price: Optional[Decimal] = None
    total_price: Optional[Decimal] = None
    supplier: Optional[str] = None
    is_imported: Optional[bool] = None
    needs_quote_seal: Optional[bool] = None
    origin_type: Optional[str] = None
    supplier_1: Optional[str] = None
    supplier_2: Optional[str] = None
    supplier_3: Optional[str] = None
    final_supplier: Optional[str] = None
    plan_usage_value: Optional[Decimal] = None
    plan_usage_unit: Optional[str] = None
    plan_usage_description: Optional[str] = None
    necessity_match_description: Optional[str] = None
    planned_purchase_date: Optional[date] = None
    planned_use_date: Optional[date] = None
    data_output_type: Optional[str] = None
    scene_id: Optional[UUID] = None


class EquipmentResponse(EquipmentBase):
    id: UUID
    scene_id: Optional[UUID] = None
    project_id: UUID
    organization_id: UUID
    created_by: UUID

    class Config:
        from_attributes = True
