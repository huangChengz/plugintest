from pydantic import BaseModel, field_validator
from typing import Optional, Union
from uuid import UUID


class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    priority: Optional[int] = 1


class ProjectCreate(ProjectBase):
    organization_id: Optional[Union[UUID, str]] = None

    @field_validator('organization_id', mode='before')
    @classmethod
    def convert_org_id(cls, v):
        if v == '' or v is None:
            return None
        if isinstance(v, str):
            return v
        return v


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[int] = None


class ProjectResponse(ProjectBase):
    id: UUID
    status: str
    created_by: UUID
    organization_id: Optional[UUID] = None

    class Config:
        from_attributes = True
