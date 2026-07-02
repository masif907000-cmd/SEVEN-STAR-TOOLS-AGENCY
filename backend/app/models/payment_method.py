from sqlalchemy import Boolean, Enum, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.payment import PaymentMethodType


class PaymentMethod(Base):
    __tablename__ = "payment_methods"

    id: Mapped[int] = mapped_column(primary_key=True)
    method_name: Mapped[PaymentMethodType] = mapped_column(Enum(PaymentMethodType), unique=True, nullable=False)
    account_number: Mapped[str] = mapped_column(String(50), nullable=False)
    account_title: Mapped[str] = mapped_column(String(120), nullable=False)
    instructions: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
