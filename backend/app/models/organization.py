from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin, UUIDMixin


class Organization(Base, UUIDMixin, TimestampMixin):
    """Organization model representing organizational units."""
    __tablename__ = "organizations"

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(50), nullable=True)
    status = Column(String(50), default="active")  # active, disabled

    # Relationships
    users = relationship("User", back_populates="organization")
    projects = relationship("Project", back_populates="organization")
    scenes = relationship("Scene", back_populates="organization")
    equipment = relationship("Equipment", back_populates="organization")
    data_records = relationship("Data", back_populates="organization")
    ai_models = relationship("AIModel", back_populates="organization")
    rd_projects = relationship("RDProject", back_populates="organization")
    custom_software = relationship("CustomSoftware", back_populates="organization")
