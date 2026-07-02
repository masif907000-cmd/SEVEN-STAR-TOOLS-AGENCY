from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel

from app.models.payment import PaymentMethodType, PaymentStatus


class PaymentCreate(BaseModel):
    tool_id: int
    method: PaymentMethodType
    transaction_ref: str | None = None


class PaymentReview(BaseModel):
    admin_note: str | None = None


class PaymentOut(BaseModel):
    id: int
    user_id: int
    tool_id: int
    amount: Decimal
    method: PaymentMethodType
    transaction_proof_url: str | None
    transaction_ref: str | None
    status: PaymentStatus
    admin_note: str | None
    submitted_at: datetime
    reviewed_at: datetime | None

    model_config = {"from_attributes": True}


class PaymentMethodOut(BaseModel):
    method_name: PaymentMethodType
    account_number: str
    account_title: str
    instructions: str | None
    is_active: bool

    model_config = {"from_attributes": True}


class PaymentMethodUpdate(BaseModel):
    account_number: str
    account_title: str
    instructions: str | None = None
    is_active: bool = True
