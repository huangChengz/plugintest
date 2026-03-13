from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.data import Data, DataEquipment, DataScene
from app.models.project import Project
from app.models.equipment import Equipment
from app.models.scene import Scene
from app.schemas.data import DataCreate, DataUpdate, DataResponse
from app.api.auth import get_current_user

router = APIRouter()


def get_organization_admin_user(current_user: User = Depends(get_current_user)):
    """Get user who has organization-level or superadmin privileges."""
    if current_user.role not in ["superadmin", "organization"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="需要组织管理员或超级管理员权限")
    return current_user


@router.get("", response_model=List[DataResponse])
def list_data(
    skip: int = 0,
    limit: int = 20,
    project_id: UUID = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List data - superadmin sees all, organization admin sees their org's data."""
    query = db.query(Data)

    # Filter by organization for non-superadmin users
    if current_user.role != "superadmin":
        query = query.filter(Data.organization_id == current_user.organization_id)
    if project_id:
        query = query.filter(Data.project_id == project_id)

    return query.offset(skip).limit(limit).all()


@router.post("", response_model=DataResponse)
def create_data(
    data: DataCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new data record."""
    # Check if project exists and user has access
    project = db.query(Project).filter(Project.id == data.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无法为其他组织创建数据记录")

    db_data = Data(
        name=data.name,
        data_type=data.data_type,
        other_data_type=data.other_data_type,
        data_total=data.data_total,
        access_permission=data.access_permission,
        is_shared_with_lab=data.is_shared_with_lab,
        description=data.description,
        processing_fee=data.processing_fee,
        compute_cycle_value=data.compute_cycle_value,
        compute_cycle_unit=data.compute_cycle_unit,
        compute_cycle_total_days=data.compute_cycle_total_days,
        source_cycle_months=data.source_cycle_months,
        cycle_data_gb=data.cycle_data_gb,
        needs_purchase=data.needs_purchase,
        purchase_fee=data.purchase_fee,
        processing_fee_detail=data.processing_fee_detail,
        project_id=data.project_id,
        organization_id=project.organization_id,
        created_by=current_user.id
    )
    db.add(db_data)
    db.flush()

    # Add source equipment associations
    if data.source_equipment_ids:
        for equipment_id in data.source_equipment_ids:
            equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
            if equipment:
                association = DataEquipment(data_id=db_data.id, equipment_id=equipment_id)
                db.add(association)

    # Add scene associations
    if data.related_scene_ids:
        for scene_id in data.related_scene_ids:
            scene = db.query(Scene).filter(Scene.id == scene_id).first()
            if scene:
                association = DataScene(data_id=db_data.id, scene_id=scene_id)
                db.add(association)

    db.commit()
    db.refresh(db_data)
    return db_data


@router.get("/{data_id}", response_model=DataResponse)
def get_data(
    data_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a data record by ID."""
    data = db.query(Data).filter(Data.id == data_id).first()
    if not data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据记录不存在")

    # Check access permission
    if current_user.role != "superadmin" and data.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此数据记录")

    return data


@router.put("/{data_id}", response_model=DataResponse)
def update_data(
    data_id: UUID,
    data: DataUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a data record."""
    db_data = db.query(Data).filter(Data.id == data_id).first()
    if not db_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据记录不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_data.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权修改此数据记录")

    update_data = data.model_dump(exclude_unset=True, exclude={"source_equipment_ids", "related_scene_ids"})

    # Handle equipment associations
    if data.source_equipment_ids is not None:
        # Remove existing associations
        db.query(DataEquipment).filter(DataEquipment.data_id == data_id).delete()
        # Add new associations
        for equipment_id in data.source_equipment_ids:
            equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
            if equipment:
                association = DataEquipment(data_id=data_id, equipment_id=equipment_id)
                db.add(association)

    # Handle scene associations
    if data.related_scene_ids is not None:
        # Remove existing associations
        db.query(DataScene).filter(DataScene.data_id == data_id).delete()
        # Add new associations
        for scene_id in data.related_scene_ids:
            scene = db.query(Scene).filter(Scene.id == scene_id).first()
            if scene:
                association = DataScene(data_id=data_id, scene_id=scene_id)
                db.add(association)

    for field, value in update_data.items():
        setattr(db_data, field, value)

    db.commit()
    db.refresh(db_data)
    return db_data


@router.delete("/{data_id}")
def delete_data(
    data_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a data record."""
    db_data = db.query(Data).filter(Data.id == data_id).first()
    if not db_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据记录不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_data.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除此数据记录")

    # Delete associations
    db.query(DataEquipment).filter(DataEquipment.data_id == data_id).delete()
    db.query(DataScene).filter(DataScene.data_id == data_id).delete()

    db.delete(db_data)
    db.commit()
    return {"message": "删除成功"}


@router.post("/{data_id}/submit", response_model=DataResponse)
def submit_data(
    data_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit data for review."""
    db_data = db.query(Data).filter(Data.id == data_id).first()
    if not db_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据记录不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_data.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权提交此数据记录")

    return db_data
