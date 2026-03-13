from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.review import ReviewStatus, ReviewTargetType


class ReviewBase(BaseModel):
    """Base review schema."""
    target_type: ReviewTargetType
    target_id: UUID
    target_name: Optional[str] = None
    comment: Optional[str] = None
    rejection_reason: Optional[str] = None


class ReviewCreate(BaseModel):
    """Schema for creating a review."""
    target_type: ReviewTargetType
    target_id: UUID
    target_name: Optional[str] = None
    comment: Optional[str] = None
    rejection_reason: Optional[str] = None
    status: ReviewStatus = ReviewStatus.PENDING


class ReviewUpdate(BaseModel):
    """Schema for updating a review."""
    status: Optional[ReviewStatus] = None
    comment: Optional[str] = None
    rejection_reason: Optional[str] = None


class ReviewResponse(ReviewBase):
    """Schema for review response."""
    id: UUID
    status: ReviewStatus
    reviewer_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReviewApprove(BaseModel):
    """Schema for approving a review."""
    comment: Optional[str] = None


class ReviewReject(BaseModel):
    """Schema for rejecting a review."""
    rejection_reason: str
    comment: Optional[str] = None
