from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.scene import Scene
from app.models.project import Project
from app.schemas.scene import SceneCreate, SceneUpdate, SceneResponse
from app.api.auth import get_current_user

router = APIRouter()


def get_organization_admin_user(current_user: User = Depends(get_current_user)):
    """Get user who has organization-level or superadmin privileges."""
    if current_user.role not in ["superadmin", "organization"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="需要组织管理员或超级管理员权限")
    return current_user


@router.get("", response_model=List[SceneResponse])
def list_scenes(
    skip: int = 0,
    limit: int = 20,
    project_id: UUID = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List scenes - superadmin sees all, organization admin sees their org's scenes."""
    query = db.query(Scene)

    # Filter by organization for non-superadmin users
    if current_user.role != "superadmin":
        query = query.filter(Scene.organization_id == current_user.organization_id)
    elif project_id:
        query = query.filter(Scene.project_id == project_id)

    return query.offset(skip).limit(limit).all()


@router.post("", response_model=SceneResponse)
def create_scene(
    scene: SceneCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new scene."""
    # Check if project exists and user has access
    project = db.query(Project).filter(Project.id == scene.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无法为其他组织创建场景")

    db_scene = Scene(
        name=scene.name,
        description=scene.description,
        research_output_type=scene.research_output_type,
        research_output_data=scene.research_output_data,
        data_type=scene.data_type,
        data_total_tb=scene.data_total_tb,
        file_size_description=scene.file_size_description,
        data_output_description=scene.data_output_description,
        project_id=scene.project_id,
        organization_id=project.organization_id,
        created_by=current_user.id
    )
    db.add(db_scene)
    db.commit()
    db.refresh(db_scene)
    return db_scene


@router.get("/{scene_id}", response_model=SceneResponse)
def get_scene(
    scene_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a scene by ID."""
    scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not scene:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="场景不存在")

    # Check access permission
    if current_user.role != "superadmin" and scene.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此场景")

    return scene


@router.put("/{scene_id}", response_model=SceneResponse)
def update_scene(
    scene_id: UUID,
    scene: SceneUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a scene."""
    db_scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not db_scene:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="场景不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_scene.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权修改此场景")

    update_data = scene.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_scene, field, value)

    db.commit()
    db.refresh(db_scene)
    return db_scene


@router.delete("/{scene_id}")
def delete_scene(
    scene_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a scene."""
    db_scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not db_scene:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="场景不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_scene.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除此场景")

    db.delete(db_scene)
    db.commit()
    return {"message": "删除成功"}


@router.post("/{scene_id}/submit", response_model=SceneResponse)
def submit_scene(
    scene_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit scene for review."""
    db_scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not db_scene:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="场景不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_scene.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权提交此场景")

    # In a real system, this would trigger an approval workflow
    # For now, we just return the scene
    return db_scene
