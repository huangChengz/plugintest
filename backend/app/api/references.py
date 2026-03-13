from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.reference import Reference
from app.schemas.reference import (
    ReferenceCreate, ReferenceUpdate, ReferenceResponse,
    ReferenceBatchCreate
)
from app.api.auth import get_current_user

router = APIRouter()


# Valid target types for references
VALID_TARGET_TYPES = [
    "scene", "equipment", "data", "ai_model", "rd_project", "custom_software"
]


@router.get("", response_model=List[ReferenceResponse])
def list_references(
    skip: int = 0,
    limit: int = 20,
    source_type: str = None,
    source_id: UUID = None,
    target_type: str = None,
    target_id: UUID = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List references."""
    query = db.query(Reference)

    if source_type:
        query = query.filter(Reference.source_type == source_type)

    if source_id:
        query = query.filter(Reference.source_id == source_id)

    if target_type:
        query = query.filter(Reference.target_type == target_type)

    if target_id:
        query = query.filter(Reference.target_id == target_id)

    return query.order_by(Reference.created_at.desc()).offset(skip).limit(limit).all()


@router.post("", response_model=ReferenceResponse)
def create_reference(
    reference: ReferenceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new reference."""
    # Validate target types
    if reference.source_type not in VALID_TARGET_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无效的源类型: {reference.source_type}"
        )

    if reference.target_type not in VALID_TARGET_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无效的目标类型: {reference.target_type}"
        )

    # Check if reference already exists
    existing = db.query(Reference).filter(
        and_(
            Reference.source_type == reference.source_type,
            Reference.source_id == reference.source_id,
            Reference.target_type == reference.target_type,
            Reference.target_id == reference.target_id
        )
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该引用关系已存在"
        )

    db_reference = Reference(
        source_type=reference.source_type,
        source_id=reference.source_id,
        target_type=reference.target_type,
        target_id=reference.target_id,
        reference_type=reference.reference_type,
        description=reference.description,
        created_by=current_user.id
    )
    db.add(db_reference)
    db.commit()
    db.refresh(db_reference)
    return db_reference


@router.post("/batch", response_model=List[ReferenceResponse])
def create_references_batch(
    data: ReferenceBatchCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Batch create references."""
    if data.source_type not in VALID_TARGET_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无效的源类型: {data.source_type}"
        )

    created_references = []

    for ref in data.references:
        if ref.target_type not in VALID_TARGET_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的目标类型: {ref.target_type}"
            )

        # Check if reference already exists
        existing = db.query(Reference).filter(
            and_(
                Reference.source_type == data.source_type,
                Reference.source_id == data.source_id,
                Reference.target_type == ref.target_type,
                Reference.target_id == ref.target_id
            )
        ).first()

        if existing:
            continue  # Skip existing references

        db_reference = Reference(
            source_type=data.source_type,
            source_id=data.source_id,
            target_type=ref.target_type,
            target_id=ref.target_id,
            reference_type=ref.reference_type,
            description=ref.description,
            created_by=current_user.id
        )
        db.add(db_reference)
        created_references.append(db_reference)

    db.commit()

    # Refresh all references
    for ref in created_references:
        db.refresh(ref)

    return created_references


@router.get("/{reference_id}", response_model=ReferenceResponse)
def get_reference(
    reference_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a reference by ID."""
    reference = db.query(Reference).filter(Reference.id == reference_id).first()
    if not reference:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="引用不存在"
        )

    return reference


@router.put("/{reference_id}", response_model=ReferenceResponse)
def update_reference(
    reference_id: UUID,
    reference: ReferenceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a reference."""
    db_reference = db.query(Reference).filter(Reference.id == reference_id).first()
    if not db_reference:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="引用不存在"
        )

    update_data = reference.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_reference, field, value)

    db.commit()
    db.refresh(db_reference)
    return db_reference


@router.delete("/{reference_id}")
def delete_reference(
    reference_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a reference."""
    db_reference = db.query(Reference).filter(Reference.id == reference_id).first()
    if not db_reference:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="引用不存在"
        )

    # Only the creator or superadmin can delete
    if current_user.role != "superadmin" and db_reference.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此引用"
        )

    db.delete(db_reference)
    db.commit()
    return {"message": "删除成功"}
