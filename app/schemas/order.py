from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class OrderCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    total: Decimal = Field(..., ge=0)
    description: Optional[str] = Field(None, max_length=255)


class OrderUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=120)
    total: Optional[Decimal] = Field(None, ge=0)
    description: Optional[str] = Field(None, max_length=255)


class OrderResponse(BaseModel):
    id: int
    title: str
    total: Decimal
    description: Optional[str] = None
    owner_id: int

    model_config = ConfigDict(from_attributes=True)
