from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.rd_project import RDProject, RDProjectScene
from app.models.project import Project
from app.models.scene import Scene
from app.schemas.rd_project import RDProjectCreate, RDProjectUpdate, RDProjectResponse
from app.api.auth import get_current_user

router = APIRouter()


def get_organization_admin_user(current_user: User = Depends(get_current_user)):
    """Get user who has organization-level or superadmin privileges."""
    if current_user.role not in ["superadmin", "organization"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="需要组织管理员或超级管理员权限")
    return current_user


@router.get("", response_model=List[RDProjectResponse])
def list_rd_projects(
    skip: int = 0,
    limit: int = 20,
    project_id: UUID = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List R&D projects - superadmin sees all, organization admin sees their org's projects."""
    query = db.query(RDProject)

    # Filter by organization for non-superadmin users
    if current_user.role != "superadmin":
        query = query.filter(RDProject.organization_id == current_user.organization_id)
    if project_id:
        query = query.filter(RDProject.project_id == project_id)

    return query.offset(skip).limit(limit).all()


@router.post("", response_model=RDProjectResponse)
def create_rd_project(
    rd_project: RDProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new R&D project."""
    # Check if project exists and user has access
    project = db.query(Project).filter(Project.id == rd_project.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无法为其他组织创建研发项目")

    db_rd_project = RDProject(
        name=rd_project.name,
        research_direction=rd_project.research_direction,
        research_content=rd_project.research_content,
        expected_result=rd_project.expected_result,
        estimated_cost=rd_project.estimated_cost,
        project_id=rd_project.project_id,
        organization_id=project.organization_id,
        created_by=current_user.id
    )
    db.add(db_rd_project)
    db.flush()

    # Add scene associations
    if rd_project.related_scene_ids:
        for scene_id in rd_project.related_scene_ids:
            scene = db.query(Scene).filter(Scene.id == scene_id).first()
            if scene:
                association = RDProjectScene(rd_project_id=db_rd_project.id, scene_id=scene_id)
                db.add(association)

    db.commit()
    db.refresh(db_rd_project)
    return db_rd_project


@router.get("/{rd_project_id}", response_model=RDProjectResponse)
def get_rd_project(
    rd_project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get an R&D project by ID."""
    rd_project = db.query(RDProject).filter(RDProject.id == rd_project_id).first()
    if not rd_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="研发项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and rd_project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此研发项目")

    return rd_project


@router.put("/{rd_project_id}", response_model=RDProjectResponse)
def update_rd_project(
    rd_project_id: UUID,
    rd_project: RDProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update an R&D project."""
    db_rd_project = db.query(RDProject).filter(RDProject.id == rd_project_id).first()
    if not db_rd_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="研发项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_rd_project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权修改此研发项目")

    update_data = rd_project.model_dump(exclude_unset=True, exclude={"related_scene_ids"})

    # Handle scene associations
    if rd_project.related_scene_ids is not None:
        db.query(RDProjectScene).filter(RDProjectScene.rd_project_id == rd_project_id).delete()
        for scene_id in rd_project.related_scene_ids:
            scene = db.query(Scene).filter(Scene.id == scene_id).first()
            if scene:
                association = RDProjectScene(rd_project_id=rd_project_id, scene_id=scene_id)
                db.add(association)

    for field, value in update_data.items():
        setattr(db_rd_project, field, value)

    db.commit()
    db.refresh(db_rd_project)
    return db_rd_project


@router.delete("/{rd_project_id}")
def delete_rd_project(
    rd_project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete an R&D project."""
    db_rd_project = db.query(RDProject).filter(RDProject.id == rd_project_id).first()
    if not db_rd_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="研发项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_rd_project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除此研发项目")

    # Delete associations
    db.query(RDProjectScene).filter(RDProjectScene.rd_project_id == rd_project_id).delete()

    db.delete(db_rd_project)
    db.commit()
    return {"message": "删除成功"}


@router.post("/{rd_project_id}/submit", response_model=RDProjectResponse)
def submit_rd_project(
    rd_project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit R&D project for review."""
    db_rd_project = db.query(RDProject).filter(RDProject.id == rd_project_id).first()
    if not db_rd_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="研发项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_rd_project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权提交此研发项目")

    return db_rd_project
