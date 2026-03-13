from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import UUID


class OrganizationBase(BaseModel):
    name: str
    description: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    status: Optional[str] = None


class OrganizationResponse(OrganizationBase):
    id: UUID
    status: str

    class Config:
        from_attributes = True
