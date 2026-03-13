from sqlalchemy import Column, String, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import relationship
from app.models.base import Base, UUIDMixin, TimestampMixin


class CustomSoftware(Base, UUIDMixin, TimestampMixin):
    """Custom Software model for data collection."""
    __tablename__ = "custom_software"

    name = Column(String(255), nullable=False)  # 软件名称
    software_type = Column(String(100), nullable=True)  # 软件类型
    description = Column(Text, nullable=True)  # 功能描述
    estimated_cost = Column(Numeric(15, 2), nullable=True)  # 预估费用

    # Relationships
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Many-to-many relationship with scenes
    related_scenes = relationship("Scene", secondary="custom_software_scene")

    project = relationship("Project", back_populates="custom_software")
    organization = relationship("Organization", back_populates="custom_software")
    creator = relationship("User")


# Association table
from app.database import Base


class CustomSoftwareScene(Base):
    """Association table for custom software and scenes."""
    __tablename__ = "custom_software_scene"
    software_id = Column(String(36), ForeignKey("custom_software.id"), primary_key=True)
    scene_id = Column(String(36), ForeignKey("scenes.id"), primary_key=True)
