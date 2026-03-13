from sqlalchemy import Column, String, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import relationship
from app.models.base import Base, UUIDMixin, TimestampMixin


class AIModel(Base, UUIDMixin, TimestampMixin):
    """AI Model for data collection."""
    __tablename__ = "ai_models"

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    model_type = Column(String(100), nullable=True)  # 模型类型（深度学习、机器学习、llm）
    model_scale = Column(String(100), nullable=True)  # 模型规模
    parameter_count = Column(String(100), nullable=True)  # 参数量
    function_type = Column(String(100), nullable=True)  # 功能类型（模型训练、推理）
    estimated_cost = Column(Numeric(15, 2), nullable=True)  # 预计总费用

    # Relationships
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Many-to-many relationships
    related_data = relationship("Data", secondary="ai_model_data")
    related_scenes = relationship("Scene", secondary="ai_model_scene")

    project = relationship("Project", back_populates="ai_models")
    organization = relationship("Organization", back_populates="ai_models")
    creator = relationship("User")


# Association tables
from app.database import Base


class AIModelData(Base):
    """Association table for AI model and data."""
    __tablename__ = "ai_model_data"
    ai_model_id = Column(String(36), ForeignKey("ai_models.id"), primary_key=True)
    data_id = Column(String(36), ForeignKey("data.id"), primary_key=True)


class AIModelScene(Base):
    """Association table for AI model and scenes."""
    __tablename__ = "ai_model_scene"
    ai_model_id = Column(String(36), ForeignKey("ai_models.id"), primary_key=True)
    scene_id = Column(String(36), ForeignKey("scenes.id"), primary_key=True)
