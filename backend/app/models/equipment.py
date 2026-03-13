from sqlalchemy import Column, String, ForeignKey, Integer, Numeric, Text, Boolean, Date
from sqlalchemy.orm import relationship
from app.models.base import Base, UUIDMixin, TimestampMixin


class Equipment(Base, UUIDMixin, TimestampMixin):
    """Equipment model for data collection equipment."""
    __tablename__ = "equipment"

    name = Column(String(255), nullable=False)
    equipment_type = Column(String(100), nullable=True)  # 设备类型（存储、虚拟、计算等）
    key_rating = Column(Integer, default=1)  # 关键星级 1-5
    procurement_method = Column(String(100), nullable=True)  # 采购方式
    usage_plan = Column(String(500), nullable=True)  # 使用计划情况
    unit_price = Column(Numeric(15, 2), nullable=True)  # 单价
    total_price = Column(Numeric(15, 2), nullable=True)  # 总价
    supplier = Column(String(255), nullable=True)  # 供应商
    is_imported = Column(Boolean, default=False)  # 是否进口
    needs_quote_seal = Column(Boolean, default=False)  # 是否需要报价盖章
    origin_type = Column(String(50), nullable=True)  # 国产or进口
    supplier_1 = Column(String(255), nullable=True)  # 供应商1
    supplier_2 = Column(String(255), nullable=True)  # 供应商2
    supplier_3 = Column(String(255), nullable=True)  # 供应商3
    final_supplier = Column(String(255), nullable=True)  # 最终选择供应商
    plan_usage_value = Column(Numeric(10, 2), nullable=True)  # 计划使用-数值
    plan_usage_unit = Column(String(50), nullable=True)  # 计划使用-单位
    plan_usage_description = Column(Text, nullable=True)  # 计划使用-说明
    necessity_match_description = Column(Text, nullable=True)  # 必要性与匹配性说明
    planned_purchase_date = Column(Date, nullable=True)  # 计划购置时间
    planned_use_date = Column(Date, nullable=True)  # 计划投用时间
    data_output_type = Column(String(200), nullable=True)  # 数据输出类型

    # Relationships
    scene_id = Column(String(36), ForeignKey("scenes.id"), nullable=True)  # 关联场景
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)

    scene = relationship("Scene", back_populates="equipment")
    project = relationship("Project", back_populates="equipment")
    organization = relationship("Organization", back_populates="equipment")
    creator = relationship("User")
