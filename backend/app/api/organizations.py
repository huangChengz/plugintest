from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.organization import Organization
from app.schemas.organization import OrganizationCreate, OrganizationUpdate, OrganizationResponse
from app.api.auth import get_current_user
from app.api.users import get_admin_user

router = APIRouter()


@router.get("", response_model=List[OrganizationResponse])
def list_organizations(
    skip: int = 0,
    limit: int = 50,
    status_filter: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List organizations - all users can see active organizations."""
    query = db.query(Organization)

    # Regular users can only see active organizations
    if current_user.role == "filler":
        query = query.filter(Organization.status == "active")

    if status_filter:
        query = query.filter(Organization.status == status_filter)

    return query.offset(skip).limit(limit).all()


@router.post("", response_model=OrganizationResponse)
def create_organization(
    organization: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """Create a new organization (admin only)."""
    # Check if organization name already exists
    existing = db.query(Organization).filter(Organization.name == organization.name).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="组织名称已存在")

    db_organization = Organization(
        name=organization.name,
        description=organization.description,
        contact_email=organization.contact_email,
        contact_phone=organization.contact_phone,
        status="active"
    )
    db.add(db_organization)
    db.commit()
    db.refresh(db_organization)
    return db_organization


@router.get("/{organization_id}", response_model=OrganizationResponse)
def get_organization(
    organization_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get an organization by ID."""
    organization = db.query(Organization).filter(Organization.id == organization_id).first()
    if not organization:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="组织不存在")

    # Regular users can only view active organizations
    if current_user.role == "filler" and organization.status != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此组织")

    return organization


@router.put("/{organization_id}", response_model=OrganizationResponse)
def update_organization(
    organization_id: UUID,
    organization: OrganizationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """Update an organization (admin only)."""
    db_organization = db.query(Organization).filter(Organization.id == organization_id).first()
    if not db_organization:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="组织不存在")

    if organization.name is not None:
        # Check for duplicate name
        existing = db.query(Organization).filter(Organization.name == organization.name, Organization.id != organization_id).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="组织名称已存在")
        db_organization.name = organization.name

    if organization.description is not None:
        db_organization.description = organization.description

    if organization.contact_email is not None:
        db_organization.contact_email = organization.contact_email

    if organization.contact_phone is not None:
        db_organization.contact_phone = organization.contact_phone

    if organization.status is not None:
        db_organization.status = organization.status

    db.commit()
    db.refresh(db_organization)
    return db_organization


@router.delete("/{organization_id}")
def delete_organization(
    organization_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """Delete an organization (admin only)."""
    db_organization = db.query(Organization).filter(Organization.id == organization_id).first()
    if not db_organization:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="组织不存在")

    # Check if organization has users
    if db_organization.users:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="该组织下有用户，无法删除")

    # Check if organization has projects
    if db_organization.projects:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="该组织下有项目，无法删除")

    db.delete(db_organization)
    db.commit()
    return {"message": "删除成功"}
