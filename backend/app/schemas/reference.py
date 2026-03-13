from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class ReferenceBase(BaseModel):
    """Base reference schema."""
    source_type: str
    source_id: UUID
    target_type: str
    target_id: UUID
    reference_type: Optional[str] = None
    description: Optional[str] = None


class ReferenceCreate(ReferenceBase):
    """Schema for creating a reference."""
    pass


class ReferenceUpdate(BaseModel):
    """Schema for updating a reference."""
    reference_type: Optional[str] = None
    description: Optional[str] = None


class ReferenceResponse(ReferenceBase):
    """Schema for reference response."""
    id: UUID
    created_by: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReferenceBatchCreate(BaseModel):
    """Schema for batch creating references."""
    source_type: str
    source_id: UUID
    references: list[ReferenceBase]
