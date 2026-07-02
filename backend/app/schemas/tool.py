from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class ToolBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str | None = None
    icon_url: str | None = None
    category: str | None = None
    price: Decimal = Decimal("0")
    duration_days: int = 30
    external_link: str | None = None
    is_premium: bool = True
    is_active: bool = True
    is_affiliate: bool = False


class ToolCreate(ToolBase):
    pass


class ToolUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    icon_url: str | None = None
    category: str | None = None
    price: Decimal | None = None
    duration_days: int | None = None
    external_link: str | None = None
    is_premium: bool | None = None
    is_active: bool | None = None
    is_affiliate: bool | None = None


class ToolOut(ToolBase):
    id: int
    slug: str
    created_at: datetime

    model_config = {"from_attributes": True}
