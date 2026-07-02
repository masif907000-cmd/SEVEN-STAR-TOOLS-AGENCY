from datetime import date, datetime

from pydantic import BaseModel

from app.models.subscription import SubscriptionStatus
from app.schemas.tool import ToolOut


class SubscriptionOut(BaseModel):
    id: int
    tool: ToolOut
    start_date: date
    end_date: date
    status: SubscriptionStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class SubscriptionGrant(BaseModel):
    user_id: int
    tool_id: int
    duration_days: int | None = None
