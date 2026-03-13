from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.llm import LLMConfig, LLMProvider
from app.schemas.llm import (
    LLMConfigCreate, LLMConfigUpdate, LLMConfigResponse,
    LLMConfigListResponse
)
from app.api.auth import get_current_user

router = APIRouter()


@router.get("", response_model=List[LLMConfigListResponse])
def list_llm_configs(
    skip: int = 0,
    limit: int = 20,
    provider: str = None,
    is_active: bool = None,
    use_case: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List LLM configurations."""
    query = db.query(LLMConfig)

    # Filter by provider
    if provider:
        try:
            provider_enum = LLMProvider(provider)
            query = query.filter(LLMConfig.provider == provider_enum)
        except ValueError:
            pass

    # Filter by active status
    if is_active is not None:
        query = query.filter(LLMConfig.is_active == is_active)

    # Filter by use case
    if use_case:
        query = query.filter(LLMConfig.use_case == use_case)

    return query.order_by(LLMConfig.is_default.desc(), LLMConfig.created_at.desc()).offset(skip).limit(limit).all()


@router.post("", response_model=LLMConfigResponse)
def create_llm_config(
    config: LLMConfigCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new LLM configuration."""
    # Check if setting as default, unset other defaults
    if config.use_case:
        db.query(LLMConfig).filter(
            LLMConfig.use_case == config.use_case,
            LLMConfig.is_default == True
        ).update({"is_default": False})

    db_config = LLMConfig(
        name=config.name,
        provider=config.provider,
        model_name=config.model_name,
        api_key=config.api_key,
        api_base=config.api_base,
        temperature=config.temperature,
        max_tokens=config.max_tokens,
        top_p=config.top_p,
        system_prompt=config.system_prompt,
        is_active=config.is_active,
        use_case=config.use_case,
        created_by=current_user.id
    )
    db.add(db_config)
    db.commit()
    db.refresh(db_config)
    return db_config


@router.get("/{config_id}", response_model=LLMConfigResponse)
def get_llm_config(
    config_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get an LLM configuration by ID."""
    config = db.query(LLMConfig).filter(LLMConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LLM 配置不存在"
        )
    return config


@router.put("/{config_id}", response_model=LLMConfigResponse)
def update_llm_config(
    config_id: UUID,
    config: LLMConfigUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update an LLM configuration."""
    db_config = db.query(LLMConfig).filter(LLMConfig.id == config_id).first()
    if not db_config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LLM 配置不存在"
        )

    update_data = config.model_dump(exclude_unset=True)

    # Handle default setting
    if update_data.get("use_case"):
        db.query(LLMConfig).filter(
            LLMConfig.use_case == update_data["use_case"],
            LLMConfig.is_default == True,
            LLMConfig.id != config_id
        ).update({"is_default": False})

    for field, value in update_data.items():
        setattr(db_config, field, value)

    db.commit()
    db.refresh(db_config)
    return db_config


@router.delete("/{config_id}")
def delete_llm_config(
    config_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete an LLM configuration."""
    db_config = db.query(LLMConfig).filter(LLMConfig.id == config_id).first()
    if not db_config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LLM 配置不存在"
        )

    # Only the creator or superadmin can delete
    if current_user.role != "superadmin" and db_config.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此 LLM 配置"
        )

    db.delete(db_config)
    db.commit()
    return {"message": "删除成功"}


@router.post("/{config_id}/set-default")
def set_default_config(
    config_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Set an LLM configuration as default for its use case."""
    db_config = db.query(LLMConfig).filter(LLMConfig.id == config_id).first()
    if not db_config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LLM 配置不存在"
        )

    # Unset other defaults for the same use case
    if db_config.use_case:
        db.query(LLMConfig).filter(
            LLMConfig.use_case == db_config.use_case,
            LLMConfig.is_default == True,
            LLMConfig.id != config_id
        ).update({"is_default": False})

    db_config.is_default = True
    db.commit()
    return {"message": "设置默认配置成功"}


@router.get("/default/{use_case}", response_model=LLMConfigResponse)
def get_default_config(
    use_case: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get the default LLM configuration for a use case."""
    config = db.query(LLMConfig).filter(
        LLMConfig.use_case == use_case,
        LLMConfig.is_default == True,
        LLMConfig.is_active == True
    ).first()

    if not config:
        # Fallback to any active config for this use case
        config = db.query(LLMConfig).filter(
            LLMConfig.use_case == use_case,
            LLMConfig.is_active == True
        ).first()

    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"未找到用例 '{use_case}' 的 LLM 配置"
        )

    return config
