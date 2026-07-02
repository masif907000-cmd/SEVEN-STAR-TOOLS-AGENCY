import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.core.deps import get_current_user, require_main_admin
from app.database import get_db
from app.models.payment import Payment, PaymentMethodType, PaymentStatus
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.tool import Tool
from app.models.user import User
from app.schemas.payment import PaymentOut, PaymentReview

router = APIRouter(prefix="/api", tags=["payments"])

ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024

UPLOAD_ROOT = Path(settings.upload_dir) / "payment_proofs"
UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)


@router.post("/payments", response_model=PaymentOut, status_code=201)
async def submit_payment(
    tool_id: int = Form(...),
    method: PaymentMethodType = Form(...),
    transaction_ref: str | None = Form(default=None),
    proof: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tool = db.get(Tool, tool_id)
    if not tool or not tool.is_active:
        raise HTTPException(status_code=404, detail="Tool not found")
    if tool.is_affiliate:
        raise HTTPException(status_code=400, detail="This tool is a free referral link and doesn't need payment")

    if proof.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Proof must be a PNG, JPEG, or WEBP image")

    contents = await proof.read()
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="Proof image must be under 5MB")

    extension = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}[proof.content_type]
    filename = f"{uuid.uuid4().hex}{extension}"
    (UPLOAD_ROOT / filename).write_bytes(contents)

    payment = Payment(
        user_id=current_user.id,
        tool_id=tool.id,
        amount=tool.price,
        method=method,
        transaction_proof_url=f"/uploads/payment_proofs/{filename}",
        transaction_ref=transaction_ref,
        status=PaymentStatus.pending,
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


@router.get("/me/payments", response_model=list[PaymentOut])
def my_payments(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(Payment)
        .filter(Payment.user_id == current_user.id)
        .order_by(Payment.submitted_at.desc())
        .all()
    )


@router.get("/admin/payments", response_model=list[PaymentOut], dependencies=[Depends(require_main_admin)])
def list_payments(status_filter: PaymentStatus | None = None, db: Session = Depends(get_db)):
    query = db.query(Payment)
    if status_filter:
        query = query.filter(Payment.status == status_filter)
    return query.order_by(Payment.submitted_at.desc()).all()


@router.post(
    "/admin/payments/{payment_id}/approve",
    response_model=PaymentOut,
    dependencies=[Depends(require_main_admin)],
)
def approve_payment(
    payment_id: int,
    payload: PaymentReview,
    db: Session = Depends(get_db),
    reviewer: User = Depends(get_current_user),
):
    payment = db.get(Payment, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    if payment.status != PaymentStatus.pending:
        raise HTTPException(status_code=400, detail="Payment already reviewed")

    tool = db.get(Tool, payment.tool_id)
    today = date.today()
    existing = (
        db.query(Subscription)
        .filter(
            Subscription.user_id == payment.user_id,
            Subscription.tool_id == payment.tool_id,
            Subscription.status == SubscriptionStatus.active,
        )
        .first()
    )
    if existing and existing.end_date >= today:
        existing.end_date = existing.end_date + timedelta(days=tool.duration_days)
    else:
        db.add(
            Subscription(
                user_id=payment.user_id,
                tool_id=payment.tool_id,
                start_date=today,
                end_date=today + timedelta(days=tool.duration_days),
                status=SubscriptionStatus.active,
            )
        )

    payment.status = PaymentStatus.approved
    payment.admin_note = payload.admin_note
    payment.reviewed_by = reviewer.id
    payment.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(payment)
    return payment


@router.post(
    "/admin/payments/{payment_id}/reject",
    response_model=PaymentOut,
    dependencies=[Depends(require_main_admin)],
)
def reject_payment(
    payment_id: int,
    payload: PaymentReview,
    db: Session = Depends(get_db),
    reviewer: User = Depends(get_current_user),
):
    payment = db.get(Payment, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    if payment.status != PaymentStatus.pending:
        raise HTTPException(status_code=400, detail="Payment already reviewed")

    payment.status = PaymentStatus.rejected
    payment.admin_note = payload.admin_note
    payment.reviewed_by = reviewer.id
    payment.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(payment)
    return payment
