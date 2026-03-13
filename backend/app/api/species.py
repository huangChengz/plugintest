from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.species import Species
from app.schemas.species import SpeciesCreate, SpeciesUpdate, SpeciesResponse
from app.api.auth import get_current_user
from app.api.users import get_admin_user

router = APIRouter()


@router.get("", response_model=List[SpeciesResponse])
def list_species(
    skip: int = 0,
    limit: int = 50,
    status_filter: str = None,
    category: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all species (only active ones for regular users)."""
    query = db.query(Species)

    # Regular users can only see active species
    if current_user.role == "filler":
        query = query.filter(Species.status == "active")

    if status_filter:
        query = query.filter(Species.status == status_filter)
    if category:
        query = query.filter(Species.category == category)

    return query.order_by(Species.display_order, Species.name).offset(skip).limit(limit).all()


@router.post("", response_model=SpeciesResponse)
def create_species(
    species: SpeciesCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """Create a new species (admin only)."""
    # Check if species name already exists
    existing = db.query(Species).filter(Species.name == species.name).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="物种名称已存在")

    if species.code:
        existing_code = db.query(Species).filter(Species.code == species.code).first()
        if existing_code:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="物种代码已存在")

    db_species = Species(
        name=species.name,
        description=species.description,
        code=species.code,
        category=species.category,
        status="active"
    )
    db.add(db_species)
    db.commit()
    db.refresh(db_species)
    return db_species


@router.get("/{species_id}", response_model=SpeciesResponse)
def get_species(
    species_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a species by ID."""
    species = db.query(Species).filter(Species.id == species_id).first()
    if not species:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="物种不存在")

    # Regular users can only view active species
    if current_user.role == "filler" and species.status != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此物种")

    return species


@router.put("/{species_id}", response_model=SpeciesResponse)
def update_species(
    species_id: UUID,
    species: SpeciesUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """Update a species (admin only)."""
    db_species = db.query(Species).filter(Species.id == species_id).first()
    if not db_species:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="物种不存在")

    if species.name is not None:
        # Check for duplicate name
        existing = db.query(Species).filter(Species.name == species.name, Species.id != species_id).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="物种名称已存在")
        db_species.name = species.name

    if species.description is not None:
        db_species.description = species.description

    if species.code is not None:
        # Check for duplicate code
        existing_code = db.query(Species).filter(Species.code == species.code, Species.id != species_id).first()
        if existing_code:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="物种代码已存在")
        db_species.code = species.code

    if species.category is not None:
        db_species.category = species.category

    if species.status is not None:
        db_species.status = species.status

    if species.display_order is not None:
        db_species.display_order = species.display_order

    db.commit()
    db.refresh(db_species)
    return db_species


@router.delete("/{species_id}")
def delete_species(
    species_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """Delete a species (admin only)."""
    db_species = db.query(Species).filter(Species.id == species_id).first()
    if not db_species:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="物种不存在")

    db.delete(db_species)
    db.commit()
    return {"message": "删除成功"}
