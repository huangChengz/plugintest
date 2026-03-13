from sqlalchemy import Column, String, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import relationship
from app.models.base import Base, UUIDMixin, TimestampMixin


class RDProject(Base, UUIDMixin, TimestampMixin):
    """R&D Project model for data collection."""
    __tablename__ = "rd_projects"

    name = Column(String(255), nullable=False)  # 项目名称
    research_direction = Column(String(255), nullable=True)  # 研发方向
    research_content = Column(Text, nullable=True)  # 研发内容
    expected_result = Column(Text, nullable=True)  # 预期成果
    estimated_cost = Column(Numeric(15, 2), nullable=True)  # 预估费用

    # Relationships
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Many-to-many relationship with scenes
    related_scenes = relationship("Scene", secondary="rd_project_scene")

    project = relationship("Project", back_populates="rd_projects")
    organization = relationship("Organization", back_populates="rd_projects")
    creator = relationship("User")


# Association table
from app.database import Base


class RDProjectScene(Base):
    """Association table for R&D project and scenes."""
    __tablename__ = "rd_project_scene"
    rd_project_id = Column(String(36), ForeignKey("rd_projects.id"), primary_key=True)
    scene_id = Column(String(36), ForeignKey("scenes.id"), primary_key=True)
