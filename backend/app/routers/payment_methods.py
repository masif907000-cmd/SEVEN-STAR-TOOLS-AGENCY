from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import require_main_admin
from app.database import get_db
from app.models.payment import PaymentMethodType
from app.models.payment_method import PaymentMethod
from app.schemas.payment import PaymentMethodOut, PaymentMethodUpdate

router = APIRouter(prefix="/api/payment-methods", tags=["payment-methods"])


@router.get("", response_model=list[PaymentMethodOut])
def list_payment_methods(db: Session = Depends(get_db)):
    return db.query(PaymentMethod).filter(PaymentMethod.is_active.is_(True)).all()


@router.put(
    "/{method_name}",
    response_model=PaymentMethodOut,
    dependencies=[Depends(require_main_admin)],
)
def upsert_payment_method(method_name: PaymentMethodType, payload: PaymentMethodUpdate, db: Session = Depends(get_db)):
    method = db.query(PaymentMethod).filter(PaymentMethod.method_name == method_name).first()
    if not method:
        method = PaymentMethod(method_name=method_name)
        db.add(method)
    method.account_number = payload.account_number
    method.account_title = payload.account_title
    method.instructions = payload.instructions
    method.is_active = payload.is_active
    db.commit()
    db.refresh(method)
    return method
