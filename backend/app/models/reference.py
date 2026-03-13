from sqlalchemy import Column, String, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.models.base import Base, UUIDMixin, TimestampMixin


class Reference(Base, UUIDMixin, TimestampMixin):
    """Reference model for linking different entities."""
    __tablename__ = "references"

    # Source entity (the entity that has the reference)
    source_type = Column(String(50), nullable=False)  # scene/equipment/data/ai_model/rd_project/custom_software
    source_id = Column(String(36), nullable=False)

    # Target entity (the entity being referenced)
    target_type = Column(String(50), nullable=False)  # scene/equipment/data/ai_model/rd_project/custom_software
    target_id = Column(String(36), nullable=False)

    # Reference metadata
    reference_type = Column(String(50), nullable=True)  # e.g., "related", "depends_on", "derived_from"
    description = Column(Text, nullable=True)  # Description of the reference relationship

    # Creator
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Relationships
    creator = relationship("User")
