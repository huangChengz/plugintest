from sqlalchemy import Column, String, Text, Integer
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin


class Species(Base, UUIDMixin, TimestampMixin):
    """Species model for breeding species/crop types."""
    __tablename__ = "species"

    name = Column(String(255), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    code = Column(String(50), nullable=True, unique=True)  # Species code for quick reference
    category = Column(String(100), nullable=True)  # e.g., grain, fruit, vegetable
    status = Column(String(50), default="active")  # active, disabled
    display_order = Column(Integer, default=0)  # For sorting in UI
