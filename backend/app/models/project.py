from sqlalchemy import Column, String, ForeignKey, Integer
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin


class Project(Base, UUIDMixin, TimestampMixin):
    """Project model for breeding research projects."""
    __tablename__ = "projects"

    name = Column(String(255), nullable=False)
    description = Column(String(1000), nullable=True)
    status = Column(String(50), default="draft")  # draft, pending, approved, rejected, completed
    priority = Column(Integer, default=1)  # 1-5 priority level
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=True)

    # Relationships
    organization = relationship("Organization", back_populates="projects")
    creator = relationship("User")
    scenes = relationship("Scene", back_populates="project")
    equipment = relationship("Equipment", back_populates="project")
    data_records = relationship("Data", back_populates="project")
    ai_models = relationship("AIModel", back_populates="project")
    rd_projects = relationship("RDProject", back_populates="project")
    custom_software = relationship("CustomSoftware", back_populates="project")
