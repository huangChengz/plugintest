from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime
from enum import Enum


class LLMProviderEnum(str, Enum):
    """LLM provider enumeration."""
    OPENAI = "openai"
    CLAUDE = "claude"
    ZHIPU = "zhipu"
    CUSTOM = "custom"


class LLMConfigBase(BaseModel):
    """Base LLM configuration schema."""
    name: str = Field(..., min_length=1, max_length=100)
    provider: LLMProviderEnum
    model_name: str = Field(..., min_length=1, max_length=100)
    api_key: Optional[str] = None
    api_base: Optional[str] = None
    temperature: int = Field(default=75, ge=0, le=100)
    max_tokens: int = Field(default=4000, ge=1)
    top_p: int = Field(default=95, ge=0, le=100)
    system_prompt: Optional[str] = None
    is_active: bool = True
    use_case: Optional[str] = None


class LLMConfigCreate(LLMConfigBase):
    """Schema for creating an LLM configuration."""
    pass


class LLMConfigUpdate(BaseModel):
    """Schema for updating an LLM configuration."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    provider: Optional[LLMProviderEnum] = None
    model_name: Optional[str] = Field(None, min_length=1, max_length=100)
    api_key: Optional[str] = None
    api_base: Optional[str] = None
    temperature: Optional[int] = Field(None, ge=0, le=100)
    max_tokens: Optional[int] = Field(None, ge=1)
    top_p: Optional[int] = Field(None, ge=0, le=100)
    system_prompt: Optional[str] = None
    is_active: Optional[bool] = None
    use_case: Optional[str] = None


class LLMConfigResponse(LLMConfigBase):
    """Schema for LLM configuration response."""
    id: UUID
    is_default: bool
    is_active: bool
    created_by: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LLMConfigListResponse(BaseModel):
    """Schema for listing LLM configurations."""
    id: UUID
    name: str
    provider: LLMProviderEnum
    model_name: str
    is_active: bool
    is_default: bool
    use_case: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ContentGenerateRequest(BaseModel):
    """Schema for generating content."""
    target_type: str
    target_id: UUID
    prompt: str
    config_id: Optional[UUID] = None  # Use specific config, or default
    max_tokens: Optional[int] = None


class ContentPolishRequest(BaseModel):
    """Schema for polishing content."""
    content_id: UUID
    instructions: Optional[str] = "润色以下内容，使其更加专业和通顺"
    config_id: Optional[UUID] = None


class ContentGenerateResponse(BaseModel):
    """Schema for generated content response."""
    generated_text: str
    config_id: UUID
    model_name: str
    provider: str
