from sqlalchemy import Column, String, ForeignKey, Integer, Numeric, Text, Boolean
from sqlalchemy.orm import relationship
from app.models.base import Base, UUIDMixin, TimestampMixin


class Data(Base, UUIDMixin, TimestampMixin):
    """Data model for collected data."""
    __tablename__ = "data"

    name = Column(String(255), nullable=False)
    data_type = Column(String(100), nullable=True)  # 数据类型
    other_data_type = Column(String(200), nullable=True)  # 其他数据类型
    data_total = Column(String(100), nullable=True)  # 数据总量
    access_permission = Column(String(50), nullable=True)  # 访问权限
    is_shared_with_lab = Column(Boolean, default=False)  # 是否与实验室共享
    description = Column(Text, nullable=True)  # 数据描述
    processing_fee = Column(Numeric(15, 2), nullable=True)  # 数据处理费（万元）
    compute_cycle_value = Column(Numeric(10, 2), nullable=True)  # 计算周期-数值
    compute_cycle_unit = Column(String(50), nullable=True)  # 计算周期-单位
    compute_cycle_total_days = Column(Integer, nullable=True)  # 计算周期-总计（天）
    source_cycle_months = Column(Integer, nullable=True)  # 来源周期（月）
    cycle_data_gb = Column(Numeric(15, 2), nullable=True)  # 周期数据量（GB）
    needs_purchase = Column(Boolean, default=False)  # 是否需要购买
    purchase_fee = Column(Numeric(15, 2), nullable=True)  # 购买费用
    processing_fee_detail = Column(Numeric(15, 2), nullable=True)  # 处理费用

    # Relationships
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Many-to-many relationships
    source_equipment = relationship("Equipment", secondary="data_equipment")
    related_scenes = relationship("Scene", secondary="data_scene")

    project = relationship("Project", back_populates="data_records")
    organization = relationship("Organization", back_populates="data_records")
    creator = relationship("User")


# Association tables for many-to-many relationships
from app.database import Base


class DataEquipment(Base):
    """Association table for data and equipment."""
    __tablename__ = "data_equipment"
    data_id = Column(String(36), ForeignKey("data.id"), primary_key=True)
    equipment_id = Column(String(36), ForeignKey("equipment.id"), primary_key=True)


class DataScene(Base):
    """Association table for data and scenes."""
    __tablename__ = "data_scene"
    data_id = Column(String(36), ForeignKey("data.id"), primary_key=True)
    scene_id = Column(String(36), ForeignKey("scenes.id"), primary_key=True)
