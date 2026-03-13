from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class ContentBase(BaseModel):
    """Base content schema."""
    target_type: str
    target_id: UUID
    version_note: Optional[str] = None
    content_data: Optional[str] = None


class ContentCreate(ContentBase):
    """Schema for creating a content version."""
    version: Optional[int] = 1
    is_current: bool = False
    is_confirmed: bool = False


class ContentUpdate(BaseModel):
    """Schema for updating a content version."""
    version_note: Optional[str] = None
    content_data: Optional[str] = None
    is_current: Optional[bool] = None


class ContentConfirm(BaseModel):
    """Schema for confirming a content version."""
    version_note: Optional[str] = None


class ContentResponse(ContentBase):
    """Schema for content response."""
    id: UUID
    version: int
    is_current: bool
    is_confirmed: bool
    confirmed_at: Optional[str]
    confirmed_by: Optional[UUID]
    created_by: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ContentListResponse(BaseModel):
    """Schema for listing content versions."""
    id: UUID
    target_type: str
    target_id: UUID
    version: int
    is_current: bool
    is_confirmed: bool
    version_note: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
