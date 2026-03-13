from sqlalchemy import Column, String, ForeignKey, Integer, Numeric, Text, Boolean, Date
from sqlalchemy.orm import relationship
from app.models.base import Base, UUIDMixin, TimestampMixin


class Scene(Base, UUIDMixin, TimestampMixin):
    """Scene model for data collection scenarios."""
    __tablename__ = "scenes"

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    research_output_type = Column(String(100), nullable=True)  # 科研产出-成果类型
    research_output_data = Column(String(100), nullable=True)  # 科研产出-数据产出
    data_type = Column(String(100), nullable=True)  # 数据类型
    data_total_tb = Column(Numeric(10, 2), nullable=True)  # 数据总量（TB）
    file_size_description = Column(String(500), nullable=True)  # 文件大小描述
    data_output_description = Column(Text, nullable=True)  # 数据产出说明

    # Project relationship
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Relationships
    project = relationship("Project", back_populates="scenes")
    organization = relationship("Organization", back_populates="scenes")
    creator = relationship("User")
    equipment = relationship("Equipment", back_populates="scene")
