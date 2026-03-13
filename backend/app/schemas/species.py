from pydantic import BaseModel
from typing import Optional
from uuid import UUID


class SpeciesBase(BaseModel):
    name: str
    description: Optional[str] = None
    code: Optional[str] = None
    category: Optional[str] = None


class SpeciesCreate(SpeciesBase):
    pass


class SpeciesUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    code: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None
    display_order: Optional[int] = None


class SpeciesResponse(SpeciesBase):
    id: UUID
    status: str
    display_order: int

    class Config:
        from_attributes = True
