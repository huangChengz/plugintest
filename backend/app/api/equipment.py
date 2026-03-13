from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.equipment import Equipment
from app.models.project import Project
from app.models.scene import Scene
from app.schemas.equipment import EquipmentCreate, EquipmentUpdate, EquipmentResponse
from app.api.auth import get_current_user

router = APIRouter()


def get_organization_admin_user(current_user: User = Depends(get_current_user)):
    """Get user who has organization-level or superadmin privileges."""
    if current_user.role not in ["superadmin", "organization"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="需要组织管理员或超级管理员权限")
    return current_user


@router.get("", response_model=List[EquipmentResponse])
def list_equipment(
    skip: int = 0,
    limit: int = 20,
    project_id: UUID = None,
    scene_id: UUID = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List equipment - superadmin sees all, organization admin sees their org's equipment."""
    query = db.query(Equipment)

    # Filter by organization for non-superadmin users
    if current_user.role != "superadmin":
        query = query.filter(Equipment.organization_id == current_user.organization_id)
    if project_id:
        query = query.filter(Equipment.project_id == project_id)
    if scene_id:
        query = query.filter(Equipment.scene_id == scene_id)

    return query.offset(skip).limit(limit).all()


@router.post("", response_model=EquipmentResponse)
def create_equipment(
    equipment: EquipmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new equipment."""
    # Check if project exists and user has access
    project = db.query(Project).filter(Project.id == equipment.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")

    # Check access permission
    if current_user.role != "superadmin" and project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无法为其他组织创建设备")

    # Check if scene exists if provided
    if equipment.scene_id:
        scene = db.query(Scene).filter(Scene.id == equipment.scene_id).first()
        if not scene:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="场景不存在")

    db_equipment = Equipment(
        name=equipment.name,
        equipment_type=equipment.equipment_type,
        key_rating=equipment.key_rating,
        procurement_method=equipment.procurement_method,
        usage_plan=equipment.usage_plan,
        unit_price=equipment.unit_price,
        total_price=equipment.total_price,
        supplier=equipment.supplier,
        is_imported=equipment.is_imported,
        needs_quote_seal=equipment.needs_quote_seal,
        origin_type=equipment.origin_type,
        supplier_1=equipment.supplier_1,
        supplier_2=equipment.supplier_2,
        supplier_3=equipment.supplier_3,
        final_supplier=equipment.final_supplier,
        plan_usage_value=equipment.plan_usage_value,
        plan_usage_unit=equipment.plan_usage_unit,
        plan_usage_description=equipment.plan_usage_description,
        necessity_match_description=equipment.necessity_match_description,
        planned_purchase_date=equipment.planned_purchase_date,
        planned_use_date=equipment.planned_use_date,
        data_output_type=equipment.data_output_type,
        project_id=equipment.project_id,
        organization_id=project.organization_id,
        created_by=current_user.id,
        scene_id=equipment.scene_id
    )
    db.add(db_equipment)
    db.commit()
    db.refresh(db_equipment)
    return db_equipment


@router.get("/{equipment_id}", response_model=EquipmentResponse)
def get_equipment(
    equipment_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get an equipment by ID."""
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")

    # Check access permission
    if current_user.role != "superadmin" and equipment.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此设备")

    return equipment


@router.put("/{equipment_id}", response_model=EquipmentResponse)
def update_equipment(
    equipment_id: UUID,
    equipment: EquipmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update an equipment."""
    db_equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not db_equipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_equipment.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权修改此设备")

    update_data = equipment.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_equipment, field, value)

    db.commit()
    db.refresh(db_equipment)
    return db_equipment


@router.delete("/{equipment_id}")
def delete_equipment(
    equipment_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete an equipment."""
    db_equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not db_equipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_equipment.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除此设备")

    db.delete(db_equipment)
    db.commit()
    return {"message": "删除成功"}


@router.post("/{equipment_id}/submit", response_model=EquipmentResponse)
def submit_equipment(
    equipment_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit equipment for review."""
    db_equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not db_equipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设备不存在")

    # Check access permission
    if current_user.role != "superadmin" and db_equipment.organization_id != current_user.organization_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权提交此设备")

    return db_equipment
