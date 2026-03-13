from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.ai_model import AIModel, AIModelData, AIModelScene
from app.models.project import Project
from app.models.data import Data
from app.models.scene import Scene
from app.schemas.ai_model import AIModelCreate, AIModelUpdate, AIModelResponse
from app.api.auth import get_current_user

router = APIRouter()


def get_organization_admin_user(current_user: User = Depends(get_current_user)):
    """Get user who has organization-level or superadmin privileges."""
    if current_user.role not in ["superadmin", "organization"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="需要组织管理员或超级管理员权限")
    return current_user


@router.get("", response_model=List[AIModelResponse])
def list_ai_models(
    skip: int = 0,
    limit: int = 20,
    project_id: UUID = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List AI models - superadmin sees all, organization admin sees their org's models."""
    query = db.query(AIModel)

    # Filter by organization for non-superadmin users
    if current_user.role != "superadmin":
        query = query.filter(AIModel.organization_id == current_user.organization_id)
    if project_id:
        query = query.filter(AIModel.project_id == project_id)

    return query.offset(skip).limit(limit).all()


@router.post("", response_model=AIModelResponse)
def create_ai_model(
    ai_model: AIModelCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new AI model."""
    # Check if project exists and user has access
    project = db.query(Project).filter(Project.id == ai_model.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无法为其他组织创建AI模型")

    db_ai_model = AIModel(
        name=ai_model.name,
        description=ai_model.description,
        model_type=ai_model.model_type,
        model_scale=ai_model.model_scale,
        parameter_count=ai_model.parameter_count,
        function_type=ai_model.function_type,
        estimated_cost=ai_model.estimated_cost,
        project_id=ai_model.project_id,
        organization_id=project.organization_id,
        created_by=current_user.id
    )
    db.add(db_ai_model)
    db.flush()

    # Add data associations
    if ai_model.related_data_ids:
        for data_id in ai_model.related_data_ids:
            data = db.query(Data).filter(Data.id == data_id).first()
            if data:
                association = AIModelData(ai_model_id=db_ai_model.id, data_id=data_id)
                db.add(association)

    # Add scene associations
    if ai_model.related_scene_ids:
        for scene_id in ai_model.related_scene_ids:
            scene = db.query(Scene).filter(Scene.id == scene_id).first()
            if scene:
                association = AIModelScene(ai_model_id=db_ai_model.id, scene_id=scene_id)
                db.add(association)

    db.commit()
    db.refresh(db_ai_model)
    return db_ai_model


@router.get("/{ai_model_id}", response_model=AIModelResponse)
def get_ai_model(
    ai_model_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get an AI model by ID."""
    ai_model = db.query(AIModel).filter(AIModel.id == ai_model_id).first()
    if not ai_model:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI模型不存在")

    # Check access permission
    if current_user.role != "superadmin" and ai_model.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此AI模型")

    return ai_model


@router.put("/{ai_model_id}", response_model=AIModelResponse)
def update_ai_model(
    ai_model_id: UUID,
    ai_model: AIModelUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update an AI model."""
    db_ai_model = db.query(AIModel).filter(AIModel.id == ai_model_id).first()
    if not db_ai_model:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI模型不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_ai_model.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权修改此AI模型")

    update_data = ai_model.model_dump(exclude_unset=True, exclude={"related_data_ids", "related_scene_ids"})

    # Handle data associations
    if ai_model.related_data_ids is not None:
        db.query(AIModelData).filter(AIModelData.ai_model_id == ai_model_id).delete()
        for data_id in ai_model.related_data_ids:
            data = db.query(Data).filter(Data.id == data_id).first()
            if data:
                association = AIModelData(ai_model_id=ai_model_id, data_id=data_id)
                db.add(association)

    # Handle scene associations
    if ai_model.related_scene_ids is not None:
        db.query(AIModelScene).filter(AIModelScene.ai_model_id == ai_model_id).delete()
        for scene_id in ai_model.related_scene_ids:
            scene = db.query(Scene).filter(Scene.id == scene_id).first()
            if scene:
                association = AIModelScene(ai_model_id=ai_model_id, scene_id=scene_id)
                db.add(association)

    for field, value in update_data.items():
        setattr(db_ai_model, field, value)

    db.commit()
    db.refresh(db_ai_model)
    return db_ai_model


@router.delete("/{ai_model_id}")
def delete_ai_model(
    ai_model_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete an AI model."""
    db_ai_model = db.query(AIModel).filter(AIModel.id == ai_model_id).first()
    if not db_ai_model:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI模型不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_ai_model.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除此AI模型")

    # Delete associations
    db.query(AIModelData).filter(AIModelData.ai_model_id == ai_model_id).delete()
    db.query(AIModelScene).filter(AIModelScene.ai_model_id == ai_model_id).delete()

    db.delete(db_ai_model)
    db.commit()
    return {"message": "删除成功"}


@router.post("/{ai_model_id}/submit", response_model=AIModelResponse)
def submit_ai_model(
    ai_model_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit AI model for review."""
    db_ai_model = db.query(AIModel).filter(AIModel.id == ai_model_id).first()
    if not db_ai_model:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI模型不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_ai_model.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权提交此AI模型")

    return db_ai_model
