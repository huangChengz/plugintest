from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from datetime import datetime
from app.database import get_db
from app.models.user import User
from app.models.content import Content
from app.schemas.content import (
    ContentCreate, ContentUpdate, ContentResponse,
    ContentConfirm, ContentListResponse
)
from app.schemas.llm import (
    ContentGenerateRequest, ContentPolishRequest,
    ContentGenerateResponse
)
from app.services.llm.generator import ContentGenerationService
from app.api.auth import get_current_user

router = APIRouter()


@router.get("", response_model=List[ContentListResponse])
def list_content_versions(
    skip: int = 0,
    limit: int = 20,
    target_type: str = None,
    target_id: UUID = None,
    is_current: bool = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List content versions."""
    query = db.query(Content)

    if target_type:
        query = query.filter(Content.target_type == target_type)

    if target_id:
        query = query.filter(Content.target_id == target_id)

    if is_current is not None:
        query = query.filter(Content.is_current == is_current)

    return query.order_by(Content.created_at.desc()).offset(skip).limit(limit).all()


@router.post("", response_model=ContentResponse)
def create_content_version(
    content: ContentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new content version."""
    # If setting as current, unset other current versions for the same target
    if content.is_current:
        db.query(Content).filter(
            Content.target_type == content.target_type,
            Content.target_id == content.target_id,
            Content.is_current == True
        ).update({"is_current": False})

    # Get the latest version number for this target
    latest = db.query(Content).filter(
        Content.target_type == content.target_type,
        Content.target_id == content.target_id
    ).order_by(Content.version.desc()).first()

    new_version = (latest.version + 1) if latest else 1

    db_content = Content(
        target_type=content.target_type,
        target_id=content.target_id,
        version=content.version or new_version,
        version_note=content.version_note,
        content_data=content.content_data,
        is_current=content.is_current,
        is_confirmed=content.is_confirmed,
        created_by=current_user.id
    )
    db.add(db_content)
    db.commit()
    db.refresh(db_content)
    return db_content


@router.get("/{content_id}", response_model=ContentResponse)
def get_content_version(
    content_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a content version by ID."""
    content = db.query(Content).filter(Content.id == content_id).first()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="内容版本不存在"
        )

    return content


@router.put("/{content_id}", response_model=ContentResponse)
def update_content_version(
    content_id: UUID,
    content: ContentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a content version."""
    db_content = db.query(Content).filter(Content.id == content_id).first()
    if not db_content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="内容版本不存在"
        )

    update_data = content.model_dump(exclude_unset=True)

    # If setting as current, unset other current versions
    if update_data.get("is_current"):
        db.query(Content).filter(
            Content.target_type == db_content.target_type,
            Content.target_id == db_content.target_id,
            Content.is_current == True,
            Content.id != content_id
        ).update({"is_current": False})

    for field, value in update_data.items():
        setattr(db_content, field, value)

    db.commit()
    db.refresh(db_content)
    return db_content


@router.post("/{content_id}/confirm", response_model=ContentResponse)
def confirm_content_version(
    content_id: UUID,
    data: ContentConfirm,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Confirm a content version."""
    db_content = db.query(Content).filter(Content.id == content_id).first()
    if not db_content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="内容版本不存在"
        )

    if db_content.is_confirmed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该版本已经确认过了"
        )

    # Update confirmation status
    db_content.is_confirmed = True
    db_content.confirmed_at = datetime.utcnow().isoformat()
    db_content.confirmed_by = current_user.id

    if data.version_note:
        db_content.version_note = data.version_note

    # If not already set as current, set it
    if not db_content.is_current:
        # Unset other current versions
        db.query(Content).filter(
            Content.target_type == db_content.target_type,
            Content.target_id == db_content.target_id,
            Content.is_current == True,
            Content.id != content_id
        ).update({"is_current": False})
        db_content.is_current = True

    db.commit()
    db.refresh(db_content)
    return db_content


@router.delete("/{content_id}")
def delete_content_version(
    content_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a content version."""
    db_content = db.query(Content).filter(Content.id == content_id).first()
    if not db_content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="内容版本不存在"
        )

    # Only the creator or superadmin can delete
    if current_user.role != "superadmin" and db_content.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此内容版本"
        )

    db.delete(db_content)
    db.commit()
    return {"message": "删除成功"}


@router.post("/generate", response_model=ContentGenerateResponse)
async def generate_content(
    request: ContentGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate content using LLM without saving.
    Returns the generated text without creating a content version.
    """
    service = ContentGenerationService(db)

    try:
        result = await service.generate_content(
            target_type=request.target_type,
            target_id=request.target_id,
            prompt=request.prompt,
            config_id=request.config_id,
            use_case="generation",
            max_tokens=request.max_tokens
        )

        return ContentGenerateResponse(
            generated_text=result["generated_text"],
            config_id=result["config_id"],
            model_name=result["model_name"],
            provider=result["provider"]
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/generate-and-save", response_model=ContentResponse)
async def generate_and_save_content(
    request: ContentGenerateRequest,
    is_current: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate content using LLM and save as a new content version.
    """
    service = ContentGenerationService(db)

    try:
        content = await service.generate_and_save_content(
            target_type=request.target_type,
            target_id=request.target_id,
            prompt=request.prompt,
            created_by=current_user.id,
            config_id=request.config_id,
            use_case="generation",
            is_current=is_current
        )
        return content
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/polish", response_model=ContentGenerateResponse)
async def polish_content(
    request: ContentPolishRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Polish existing content using LLM without saving.
    Returns the polished text without creating a new version.
    """
    service = ContentGenerationService(db)

    try:
        result = await service.polish_content(
            content_id=request.content_id,
            instructions=request.instructions,
            config_id=request.config_id,
            use_case="polish"
        )

        return ContentGenerateResponse(
            generated_text=result["polished_text"],
            config_id=result["config_id"],
            model_name=result["model_name"],
            provider=result["provider"]
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/polish-and-save", response_model=ContentResponse)
async def polish_and_save_content(
    request: ContentPolishRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Polish content using LLM and save as a new version.
    """
    service = ContentGenerationService(db)

    try:
        content = await service.polish_and_save_content(
            content_id=request.content_id,
            created_by=current_user.id,
            instructions=request.instructions,
            config_id=request.config_id,
            use_case="polish"
        )
        return content
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
