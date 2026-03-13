from sqlalchemy import Column, String, ForeignKey, Integer, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.models.base import Base, UUIDMixin, TimestampMixin
import enum


class ReviewStatus(str, enum.Enum):
    """Review status enumeration."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class ReviewTargetType(str, enum.Enum):
    """Review target type enumeration."""
    SCENE = "scene"
    EQUIPMENT = "equipment"
    DATA = "data"
    AI_MODEL = "ai_model"
    RD_PROJECT = "rd_project"
    CUSTOM_SOFTWARE = "custom_software"


class Review(Base, UUIDMixin, TimestampMixin):
    """Review model for reviewing data collection entities."""
    __tablename__ = "reviews"

    # Review target information
    target_type = Column(SQLEnum(ReviewTargetType), nullable=False)  # scene/equipment/data/ai_model/rd_project/custom_software
    target_id = Column(String(36), nullable=False)  # ID of the target entity
    target_name = Column(String(255), nullable=True)  # Name of the target entity (denormalized for display)

    # Review information
    status = Column(SQLEnum(ReviewStatus), default=ReviewStatus.PENDING, nullable=False)
    comment = Column(Text, nullable=True)  # Review comment
    rejection_reason = Column(Text, nullable=True)  # Reason for rejection

    # Reviewer information
    reviewer_id = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Relationships
    reviewer = relationship("User")
