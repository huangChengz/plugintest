"""
Budget API
预算汇总和预算详情
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel

from app.database import get_db
from app.models.project import Project
from app.models.equipment import Equipment
from app.models.data import Data
from app.models.ai_model import AIModel
from app.models.custom_software import CustomSoftware
from app.models.rd_project import RDProject

router = APIRouter()


# Pydantic schemas
class BudgetSummary(BaseModel):
    equipment_total: float
    data_total: float
    ai_model_total: float
    software_total: float
    rd_project_total: float
    grand_total: float


class BudgetDetail(BaseModel):
    equipment: List[dict] = []
    data: List[dict] = []
    ai_models: List[dict] = []
    custom_software: List[dict] = []
    rd_projects: List[dict] = []


class ProjectBudgetResponse(BaseModel):
    project_id: str
    project_name: str
    summary: BudgetSummary
    details: BudgetDetail


@router.get("/budget/{project_id}", response_model=ProjectBudgetResponse)
async def get_project_budget(project_id: UUID, db: Session = Depends(get_db)):
    """
    获取项目预算汇总信息
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    # 获取设备
    equipment = db.query(Equipment).filter(Equipment.project_id == project_id).all()

    # 获取数据
    data_records = db.query(Data).filter(Data.project_id == project_id).all()

    # 获取AI模型
    ai_models = db.query(AIModel).filter(AIModel.project_id == project_id).all()

    # 获取定制软件
    custom_software = db.query(CustomSoftware).filter(CustomSoftware.project_id == project_id).all()

    # 获取研发项目
    rd_projects = db.query(RDProject).filter(RDProject.project_id == project_id).all()

    # 计算各项费用
    equipment_total = sum(float(eq.total_price or 0) for eq in equipment)
    data_total = sum(
        float(d.processing_fee or 0) + float(d.purchase_fee or 0) + float(d.processing_fee_detail or 0)
        for d in data_records
    )
    ai_model_total = sum(float(m.estimated_cost or 0) for m in ai_models)
    software_total = sum(float(s.estimated_cost or 0) for s in custom_software)
    rd_project_total = sum(float(r.estimated_cost or 0) for r in rd_projects)

    summary = BudgetSummary(
        equipment_total=equipment_total,
        data_total=data_total,
        ai_model_total=ai_model_total,
        software_total=software_total,
        rd_project_total=rd_project_total,
        grand_total=equipment_total + data_total + ai_model_total + software_total + rd_project_total
    )

    details = BudgetDetail(
        equipment=[
            {
                'id': str(eq.id),
                'name': eq.name,
                'equipment_type': eq.equipment_type,
                'total_price': float(eq.total_price or 0) if eq.total_price else 0
            }
            for eq in equipment
        ],
        data=[
            {
                'id': str(d.id),
                'name': d.name,
                'data_type': d.data_type,
                'processing_fee': float(d.processing_fee or 0) if d.processing_fee else 0,
                'purchase_fee': float(d.purchase_fee or 0) if d.purchase_fee else 0,
                'total': float(d.processing_fee or 0) + float(d.purchase_fee or 0) + float(d.processing_fee_detail or 0)
            }
            for d in data_records
        ],
        ai_models=[
            {
                'id': str(m.id),
                'name': m.name,
                'model_type': m.model_type,
                'estimated_cost': float(m.estimated_cost or 0) if m.estimated_cost else 0
            }
            for m in ai_models
        ],
        custom_software=[
            {
                'id': str(s.id),
                'name': s.name,
                'software_type': s.software_type,
                'estimated_cost': float(s.estimated_cost or 0) if s.estimated_cost else 0
            }
            for s in custom_software
        ],
        rd_projects=[
            {
                'id': str(r.id),
                'name': r.name,
                'research_direction': r.research_direction,
                'estimated_cost': float(r.estimated_cost or 0) if r.estimated_cost else 0
            }
            for r in rd_projects
        ]
    )

    return ProjectBudgetResponse(
        project_id=str(project.id),
        project_name=project.name,
        summary=summary,
        details=details
    )


@router.get("/budget/{project_id}/summary", response_model=BudgetSummary)
async def get_budget_summary(project_id: UUID, db: Session = Depends(get_db)):
    """
    获取项目预算汇总（仅汇总数据）
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    # 获取各项费用
    equipment = db.query(Equipment).filter(Equipment.project_id == project_id).all()
    data_records = db.query(Data).filter(Data.project_id == project_id).all()
    ai_models = db.query(AIModel).filter(AIModel.project_id == project_id).all()
    custom_software = db.query(CustomSoftware).filter(CustomSoftware.project_id == project_id).all()
    rd_projects = db.query(RDProject).filter(RDProject.project_id == project_id).all()

    equipment_total = sum(float(eq.total_price or 0) for eq in equipment)
    data_total = sum(
        float(d.processing_fee or 0) + float(d.purchase_fee or 0) + float(d.processing_fee_detail or 0)
        for d in data_records
    )
    ai_model_total = sum(float(m.estimated_cost or 0) for m in ai_models)
    software_total = sum(float(s.estimated_cost or 0) for s in custom_software)
    rd_project_total = sum(float(r.estimated_cost or 0) for r in rd_projects)

    return BudgetSummary(
        equipment_total=equipment_total,
        data_total=data_total,
        ai_model_total=ai_model_total,
        software_total=software_total,
        rd_project_total=rd_project_total,
        grand_total=equipment_total + data_total + ai_model_total + software_total + rd_project_total
    )


@router.get("/budget/organization/{organization_id}")
async def get_organization_budget_summary(organization_id: UUID, db: Session = Depends(get_db)):
    """
    获取组织下所有项目的预算汇总
    """
    projects = db.query(Project).filter(Project.organization_id == organization_id).all()

    if not projects:
        return {
            'organization_id': str(organization_id),
            'project_count': 0,
            'total_budget': 0,
            'projects': []
        }

    project_budgets = []

    for project in projects:
        # 获取各项费用
        equipment = db.query(Equipment).filter(Equipment.project_id == project.id).all()
        data_records = db.query(Data).filter(Data.project_id == project.id).all()
        ai_models = db.query(AIModel).filter(AIModel.project_id == project.id).all()
        custom_software = db.query(CustomSoftware).filter(CustomSoftware.project_id == project.id).all()
        rd_projects = db.query(RDProject).filter(RDProject.project_id == project.id).all()

        equipment_total = sum(float(eq.total_price or 0) for eq in equipment)
        data_total = sum(
            float(d.processing_fee or 0) + float(d.purchase_fee or 0) + float(d.processing_fee_detail or 0)
            for d in data_records
        )
        ai_model_total = sum(float(m.estimated_cost or 0) for m in ai_models)
        software_total = sum(float(s.estimated_cost or 0) for s in custom_software)
        rd_project_total = sum(float(r.estimated_cost or 0) for r in rd_projects)

        project_total = equipment_total + data_total + ai_model_total + software_total + rd_project_total

        project_budgets.append({
            'project_id': str(project.id),
            'project_name': project.name,
            'equipment_total': equipment_total,
            'data_total': data_total,
            'ai_model_total': ai_model_total,
            'software_total': software_total,
            'rd_project_total': rd_project_total,
            'total': project_total
        })

    total_budget = sum(p['total'] for p in project_budgets)

    return {
        'organization_id': str(organization_id),
        'project_count': len(projects),
        'total_budget': total_budget,
        'projects': project_budgets
    }
