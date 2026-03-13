from sqlalchemy import Column, String, ForeignKey, Integer, Text, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.models.base import Base, UUIDMixin, TimestampMixin
import enum


class ContentStatus(str, enum.Enum):
    """Content status enumeration."""
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class Content(Base, UUIDMixin, TimestampMixin):
    """Content version model for version management."""
    __tablename__ = "content"

    # Content target information
    target_type = Column(String(50), nullable=False)  # scene/equipment/data/ai_model/rd_project/custom_software
    target_id = Column(String(36), nullable=False)  # ID of the target entity

    # Version information
    version = Column(Integer, nullable=False, default=1)
    version_note = Column(Text, nullable=True)  # Version description/changelog
    content_data = Column(Text, nullable=True)  # JSON serialized content snapshot

    # Status
    is_current = Column(Boolean, default=False)  # Is this the current version
    is_confirmed = Column(Boolean, default=False)  # Has this version been confirmed

    # Confirmation information
    confirmed_at = Column(String(100), nullable=True)  # Confirmation timestamp
    confirmed_by = Column(String(36), ForeignKey("users.id"), nullable=True)

    # Creator
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Relationships
    creator_user = relationship("User", foreign_keys=[created_by])
    confirmer = relationship("User", foreign_keys=[confirmed_by])
