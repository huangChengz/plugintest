from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from datetime import datetime
from app.database import get_db
from app.models.user import User
from app.models.review import Review, ReviewStatus, ReviewTargetType
from app.models.scene import Scene
from app.models.equipment import Equipment
from app.models.data import Data
from app.models.ai_model import AIModel
from app.models.rd_project import RDProject
from app.models.custom_software import CustomSoftware
from app.schemas.review import (
    ReviewCreate, ReviewUpdate, ReviewResponse,
    ReviewApprove, ReviewReject
)
from app.api.auth import get_current_user

router = APIRouter()


def get_review_admin_user(current_user: User = Depends(get_current_user)):
    """Get user who has review/admin privileges."""
    if current_user.role not in ["superadmin", "organization"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要组织管理员或超级管理员权限"
        )
    return current_user


def get_target_entity(target_type: ReviewTargetType, target_id: UUID, db: Session):
    """Get the target entity based on type and ID."""
    target_model_map = {
        ReviewTargetType.SCENE: Scene,
        ReviewTargetType.EQUIPMENT: Equipment,
        ReviewTargetType.DATA: Data,
        ReviewTargetType.AI_MODEL: AIModel,
        ReviewTargetType.RD_PROJECT: RDProject,
        ReviewTargetType.CUSTOM_SOFTWARE: CustomSoftware,
    }

    model = target_model_map.get(target_type)
    if not model:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"未知的审核目标类型: {target_type}"
        )

    entity = db.query(model).filter(model.id == target_id).first()
    if not entity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"审核目标不存在"
        )

    return entity


@router.get("", response_model=List[ReviewResponse])
def list_reviews(
    skip: int = 0,
    limit: int = 20,
    target_type: ReviewTargetType = None,
    target_id: UUID = None,
    status: ReviewStatus = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List reviews - superadmin sees all, organization admin sees their org's reviews."""
    query = db.query(Review)

    # Filter by organization for non-superadmin users
    if current_user.role != "superadmin":
        # Get user's organization entity IDs
        query = query.filter(Review.reviewer_id == current_user.id)

    if target_type:
        query = query.filter(Review.target_type == target_type)

    if target_id:
        query = query.filter(Review.target_id == target_id)

    if status:
        query = query.filter(Review.status == status)

    return query.order_by(Review.created_at.desc()).offset(skip).limit(limit).all()


@router.post("", response_model=ReviewResponse)
def create_review(
    review: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_review_admin_user)
):
    """Create a new review."""
    # Verify target entity exists
    entity = get_target_entity(review.target_type, review.target_id, db)

    # Check if there's already a pending review for this target
    existing_review = db.query(Review).filter(
        Review.target_type == review.target_type,
        Review.target_id == review.target_id,
        Review.status == ReviewStatus.PENDING
    ).first()

    if existing_review:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该目标已存在待审核的记录"
        )

    db_review = Review(
        target_type=review.target_type,
        target_id=review.target_id,
        target_name=review.target_name or getattr(entity, 'name', str(entity.id)),
        status=review.status,
        comment=review.comment,
        rejection_reason=review.rejection_reason,
        reviewer_id=current_user.id
    )
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    return db_review


@router.get("/{review_id}", response_model=ReviewResponse)
def get_review(
    review_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a review by ID."""
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="审核记录不存在"
        )

    return review


@router.put("/{review_id}/approve", response_model=ReviewResponse)
def approve_review(
    review_id: UUID,
    data: ReviewApprove,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_review_admin_user)
):
    """Approve a review."""
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="审核记录不存在"
        )

    if review.status != ReviewStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只能审核待处理的记录"
        )

    # Update review status
    review.status = ReviewStatus.APPROVED
    if data.comment:
        review.comment = data.comment

    db.commit()
    db.refresh(review)

    return review


@router.put("/{review_id}/reject", response_model=ReviewResponse)
def reject_review(
    review_id: UUID,
    data: ReviewReject,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_review_admin_user)
):
    """Reject a review."""
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="审核记录不存在"
        )

    if review.status != ReviewStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只能审核待处理的记录"
        )

    # Update review status
    review.status = ReviewStatus.REJECTED
    review.rejection_reason = data.rejection_reason
    if data.comment:
        review.comment = data.comment

    db.commit()
    db.refresh(review)

    return review


@router.delete("/{review_id}")
def delete_review(
    review_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a review."""
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="审核记录不存在"
        )

    # Only the reviewer or superadmin can delete
    if current_user.role != "superadmin" and review.reviewer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此审核记录"
        )

    db.delete(review)
    db.commit()
    return {"message": "删除成功"}
