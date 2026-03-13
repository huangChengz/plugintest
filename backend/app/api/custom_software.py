from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.custom_software import CustomSoftware, CustomSoftwareScene
from app.models.project import Project
from app.models.scene import Scene
from app.schemas.custom_software import CustomSoftwareCreate, CustomSoftwareUpdate, CustomSoftwareResponse
from app.api.auth import get_current_user

router = APIRouter()


def get_organization_admin_user(current_user: User = Depends(get_current_user)):
    """Get user who has organization-level or superadmin privileges."""
    if current_user.role not in ["superadmin", "organization"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="需要组织管理员或超级管理员权限")
    return current_user


@router.get("", response_model=List[CustomSoftwareResponse])
def list_custom_software(
    skip: int = 0,
    limit: int = 20,
    project_id: UUID = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List custom software - superadmin sees all, organization admin sees their org's software."""
    query = db.query(CustomSoftware)

    # Filter by organization for non-superadmin users
    if current_user.role != "superadmin":
        query = query.filter(CustomSoftware.organization_id == current_user.organization_id)
    if project_id:
        query = query.filter(CustomSoftware.project_id == project_id)

    return query.offset(skip).limit(limit).all()


@router.post("", response_model=CustomSoftwareResponse)
def create_custom_software(
    software: CustomSoftwareCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new custom software."""
    # Check if project exists and user has access
    project = db.query(Project).filter(Project.id == software.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无法为其他组织创建定制软件")

    db_software = CustomSoftware(
        name=software.name,
        software_type=software.software_type,
        description=software.description,
        estimated_cost=software.estimated_cost,
        project_id=software.project_id,
        organization_id=project.organization_id,
        created_by=current_user.id
    )
    db.add(db_software)
    db.flush()

    # Add scene associations
    if software.related_scene_ids:
        for scene_id in software.related_scene_ids:
            scene = db.query(Scene).filter(Scene.id == scene_id).first()
            if scene:
                association = CustomSoftwareScene(software_id=db_software.id, scene_id=scene_id)
                db.add(association)

    db.commit()
    db.refresh(db_software)
    return db_software


@router.get("/{software_id}", response_model=CustomSoftwareResponse)
def get_custom_software(
    software_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a custom software by ID."""
    software = db.query(CustomSoftware).filter(CustomSoftware.id == software_id).first()
    if not software:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="定制软件不存在")

    # Check access permission
    if current_user.role != "superadmin" and software.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此定制软件")

    return software


@router.put("/{software_id}", response_model=CustomSoftwareResponse)
def update_custom_software(
    software_id: UUID,
    software: CustomSoftwareUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a custom software."""
    db_software = db.query(CustomSoftware).filter(CustomSoftware.id == software_id).first()
    if not db_software:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="定制软件不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_software.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权修改此定制软件")

    update_data = software.model_dump(exclude_unset=True, exclude={"related_scene_ids"})

    # Handle scene associations
    if software.related_scene_ids is not None:
        db.query(CustomSoftwareScene).filter(CustomSoftwareScene.software_id == software_id).delete()
        for scene_id in software.related_scene_ids:
            scene = db.query(Scene).filter(Scene.id == scene_id).first()
            if scene:
                association = CustomSoftwareScene(software_id=software_id, scene_id=scene_id)
                db.add(association)

    for field, value in update_data.items():
        setattr(db_software, field, value)

    db.commit()
    db.refresh(db_software)
    return db_software


@router.delete("/{software_id}")
def delete_custom_software(
    software_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a custom software."""
    db_software = db.query(CustomSoftware).filter(CustomSoftware.id == software_id).first()
    if not db_software:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="定制软件不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_software.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除此定制软件")

    # Delete associations
    db.query(CustomSoftwareScene).filter(CustomSoftwareScene.software_id == software_id).delete()

    db.delete(db_software)
    db.commit()
    return {"message": "删除成功"}


@router.post("/{software_id}/submit", response_model=CustomSoftwareResponse)
def submit_custom_software(
    software_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit custom software for review."""
    db_software = db.query(CustomSoftware).filter(CustomSoftware.id == software_id).first()
    if not db_software:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="定制软件不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_software.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权提交此定制软件")

    return db_software
