from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_reseller
from app.database import get_db
from app.models.plan import Plan
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.tool import Tool
from app.models.user import User
from app.schemas.plan import PlanGrant
from app.schemas.subscription import SubscriptionGrant, SubscriptionOut

router = APIRouter(tags=["subscriptions"])


@router.get("/api/me/subscriptions", response_model=list[SubscriptionOut])
def my_subscriptions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    subs = (
        db.query(Subscription)
        .filter(Subscription.user_id == current_user.id)
        .order_by(Subscription.end_date.desc())
        .all()
    )
    today = date.today()
    changed = False
    for sub in subs:
        if sub.status == SubscriptionStatus.active and sub.end_date < today:
            sub.status = SubscriptionStatus.expired
            changed = True
    if changed:
        db.commit()
    return subs


@router.get(
    "/api/admin/subscriptions",
    response_model=list[SubscriptionOut],
    dependencies=[Depends(require_reseller)],
)
def list_subscriptions(user_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(Subscription)
    if user_id:
        query = query.filter(Subscription.user_id == user_id)
    return query.order_by(Subscription.created_at.desc()).all()


@router.post(
    "/api/admin/subscriptions/grant",
    response_model=SubscriptionOut,
    status_code=201,
    dependencies=[Depends(require_reseller)],
)
def grant_subscription(payload: SubscriptionGrant, db: Session = Depends(get_db)):
    user = db.get(User, payload.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    tool = db.get(Tool, payload.tool_id)
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    if tool.is_affiliate:
        raise HTTPException(status_code=400, detail="Affiliate tools don't require activation")

    duration = payload.duration_days or tool.duration_days
    today = date.today()

    existing = (
        db.query(Subscription)
        .filter(
            Subscription.user_id == user.id,
            Subscription.tool_id == tool.id,
            Subscription.status == SubscriptionStatus.active,
        )
        .first()
    )
    if existing and existing.end_date >= today:
        existing.end_date = existing.end_date + timedelta(days=duration)
        db.commit()
        db.refresh(existing)
        return existing

    sub = Subscription(
        user_id=user.id,
        tool_id=tool.id,
        start_date=today,
        end_date=today + timedelta(days=duration),
        status=SubscriptionStatus.active,
    )
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return sub


@router.post(
    "/api/admin/subscriptions/{subscription_id}/revoke",
    response_model=SubscriptionOut,
    dependencies=[Depends(require_reseller)],
)
def revoke_subscription(subscription_id: int, db: Session = Depends(get_db)):
    sub = db.get(Subscription, subscription_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")
    sub.status = SubscriptionStatus.expired
    sub.end_date = date.today()
    db.commit()
    db.refresh(sub)
    return sub


@router.post(
    "/api/admin/subscriptions/grant-plan",
    response_model=list[SubscriptionOut],
    status_code=201,
    dependencies=[Depends(require_reseller)],
)
def grant_plan(payload: PlanGrant, db: Session = Depends(get_db)):
    user = db.get(User, payload.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    plan = db.get(Plan, payload.plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    duration = payload.duration_days or plan.duration_days
    today = date.today()
    results = []

    for tool in plan.tools:
        existing = (
            db.query(Subscription)
            .filter(
                Subscription.user_id == user.id,
                Subscription.tool_id == tool.id,
                Subscription.status == SubscriptionStatus.active,
            )
            .first()
        )
        if existing and existing.end_date >= today:
            existing.end_date = existing.end_date + timedelta(days=duration)
            results.append(existing)
        else:
            sub = Subscription(
                user_id=user.id,
                tool_id=tool.id,
                start_date=today,
                end_date=today + timedelta(days=duration),
                status=SubscriptionStatus.active,
            )
            db.add(sub)
            results.append(sub)

    db.commit()
    for sub in results:
        db.refresh(sub)
    return results


@router.get(
    "/api/plans",
    response_model=list,
)
def list_public_plans(db: Session = Depends(get_db)):
    from app.schemas.plan import PlanOut
    plans = db.query(Plan).filter(Plan.is_active.is_(True)).order_by(Plan.name).all()
    return [PlanOut.model_validate(p) for p in plans]
