from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.api.auth import get_current_user

router = APIRouter()


def get_organization_admin_user(current_user: User = Depends(get_current_user)):
    """Get user who has organization-level or superadmin privileges."""
    if current_user.role not in ["superadmin", "organization"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="需要组织管理员或超级管理员权限")
    return current_user


@router.get("")
def list_projects(
    skip: int = 0,
    limit: int = 20,
    page: int = 1,
    page_size: int = 20,
    search: str = "",
    organization_id: UUID = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List projects - superadmin sees all, organization admin sees their org's projects."""
    query = db.query(Project)

    # Support pagination
    if page > 1:
        skip = (page - 1) * page_size
        limit = page_size

    # Support search
    if search:
        query = query.filter(Project.name.contains(search))

    # Filter by organization for non-superadmin users
    if current_user.role != "superadmin":
        query = query.filter((Project.organization_id == current_user.organization_id) | (Project.organization_id == None))
    elif organization_id:
        query = query.filter(Project.organization_id == organization_id)

    total = query.count()
    items = query.offset(skip).limit(limit).all()
    return {"items": items, "total": total}


@router.post("", response_model=ProjectResponse)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new project."""
    # Convert organization_id to string
    org_id = None
    if project.organization_id:
        org_id = str(project.organization_id)
    elif current_user.organization_id:
        org_id = str(current_user.organization_id)

    db_project = Project(
        name=project.name,
        description=project.description,
        priority=project.priority,
        created_by=current_user.id,
        organization_id=org_id,
        status="draft"
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a project by ID."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此项目")

    return project


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: UUID,
    project: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_organization_admin_user)
):
    """Update a project."""
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权修改此项目")

    if project.name is not None:
        db_project.name = project.name
    if project.description is not None:
        db_project.description = project.description
    if project.status is not None:
        db_project.status = project.status
    if project.priority is not None:
        db_project.priority = project.priority

    db.commit()
    db.refresh(db_project)
    return db_project


@router.delete("/{project_id}")
def delete_project(
    project_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_organization_admin_user)
):
    """Delete a project."""
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除此项目")

    db.delete(db_project)
    db.commit()
    return {"message": "删除成功"}
