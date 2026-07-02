from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.schemas.tool import ToolOut


class PlanCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str | None = None
    price: Decimal = Decimal("0")
    duration_days: int = 30
    is_active: bool = True
    tool_ids: list[int] = []


class PlanUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price: Decimal | None = None
    duration_days: int | None = None
    is_active: bool | None = None
    tool_ids: list[int] | None = None


class PlanOut(BaseModel):
    id: int
    slug: str
    name: str
    description: str | None
    price: Decimal
    duration_days: int
    is_active: bool
    created_at: datetime
    tools: list[ToolOut] = []

    model_config = {"from_attributes": True}


class PlanGrant(BaseModel):
    user_id: int
    plan_id: int
    duration_days: int | None = None
