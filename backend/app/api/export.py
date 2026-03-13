"""
Export API
导出Word和Excel文档
"""
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID

from app.database import get_db
from app.models.project import Project
from app.models.equipment import Equipment
from app.models.data import Data
from app.models.ai_model import AIModel
from app.models.custom_software import CustomSoftware
from app.models.rd_project import RDProject
from app.services.export.word_service import export_project_to_word
from app.services.export.excel_service import export_project_to_excel

router = APIRouter()


def get_project_with_details(db: Session, project_id: UUID) -> dict:
    """获取项目及其所有详情"""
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

    # 计算预算汇总
    equipment_total = sum(float(eq.total_price or 0) for eq in equipment)
    data_total = sum(
        float(d.processing_fee or 0) + float(d.purchase_fee or 0) + float(d.processing_fee_detail or 0)
        for d in data_records
    )
    ai_model_total = sum(float(m.estimated_cost or 0) for m in ai_models)
    software_total = sum(float(s.estimated_cost or 0) for s in custom_software)
    rd_project_total = sum(float(r.estimated_cost or 0) for r in rd_projects)

    budget_summary = {
        'equipment_total': equipment_total,
        'data_total': data_total,
        'ai_model_total': ai_model_total,
        'software_total': software_total,
        'rd_project_total': rd_project_total,
        'grand_total': equipment_total + data_total + ai_model_total + software_total + rd_project_total
    }

    return {
        'id': str(project.id),
        'name': project.name,
        'description': project.description,
        'organization': project.organization.name if project.organization else "崖州湾国家实验室",
        'status': project.status,
        'scenes': [],  # 可以后续添加场景数据
        'equipment': [
            {
                'name': eq.name,
                'equipment_type': eq.equipment_type,
                'key_rating': eq.key_rating,
                'procurement_method': eq.procurement_method,
                'unit_price': float(eq.unit_price or 0) if eq.unit_price else 0,
                'total_price': float(eq.total_price or 0) if eq.total_price else 0,
                'supplier': eq.supplier,
                'is_imported': eq.is_imported,
                'planned_purchase_date': eq.planned_purchase_date.isoformat() if eq.planned_purchase_date else None
            }
            for eq in equipment
        ],
        'data_records': [
            {
                'name': d.name,
                'data_type': d.data_type,
                'data_total': d.data_total,
                'processing_fee': float(d.processing_fee or 0) if d.processing_fee else 0,
                'purchase_fee': float(d.purchase_fee or 0) if d.purchase_fee else 0,
                'processing_fee_detail': float(d.processing_fee_detail or 0) if d.processing_fee_detail else 0,
                'compute_cycle_total_days': d.compute_cycle_total_days,
                'cycle_data_gb': float(d.cycle_data_gb or 0) if d.cycle_data_gb else 0,
                'description': d.description
            }
            for d in data_records
        ],
        'ai_models': [
            {
                'name': m.name,
                'model_type': m.model_type,
                'model_scale': m.model_scale,
                'parameter_count': m.parameter_count,
                'function_type': m.function_type,
                'estimated_cost': float(m.estimated_cost or 0) if m.estimated_cost else 0,
                'description': m.description
            }
            for m in ai_models
        ],
        'custom_software': [
            {
                'name': s.name,
                'software_type': s.software_type,
                'description': s.description,
                'estimated_cost': float(s.estimated_cost or 0) if s.estimated_cost else 0
            }
            for s in custom_software
        ],
        'rd_projects': [
            {
                'name': r.name,
                'research_direction': r.research_direction,
                'research_content': r.research_content,
                'expected_result': r.expected_result,
                'estimated_cost': float(r.estimated_cost or 0) if r.estimated_cost else 0
            }
            for r in rd_projects
        ],
        'budget_summary': budget_summary
    }


@router.get("/export/word/{project_id}")
async def export_word(project_id: UUID, db: Session = Depends(get_db)):
    """
    导出项目为Word文档
    """
    try:
        project_data = get_project_with_details(db, project_id)
        word_bytes = export_project_to_word(project_data)

        return Response(
            content=word_bytes,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={
                "Content-Disposition": f"attachment; filename=项目可行性研究报告_{project_data['name']}.docx"
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出Word文档失败: {str(e)}")


@router.get("/export/excel/{project_id}")
async def export_excel(project_id: UUID, db: Session = Depends(get_db)):
    """
    导出项目预算为Excel文档
    """
    try:
        project_data = get_project_with_details(db, project_id)
        excel_bytes = export_project_to_excel(project_data)

        return Response(
            content=excel_bytes,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename=项目预算表_{project_data['name']}.xlsx"
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出Excel文档失败: {str(e)}")
