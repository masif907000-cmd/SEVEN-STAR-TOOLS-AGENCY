from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import require_main_admin, require_tool_reader
from app.core.utils import slugify
from app.database import get_db
from app.models.plan import Plan
from app.models.tool import Tool
from app.schemas.plan import PlanCreate, PlanOut, PlanUpdate

router = APIRouter(prefix="/api/admin/plans", tags=["plans"])


def _unique_slug(db: Session, name: str, exclude_id: int | None = None) -> str:
    base = slugify(name) or "plan"
    slug = base
    counter = 2
    while True:
        q = db.query(Plan).filter(Plan.slug == slug)
        if exclude_id:
            q = q.filter(Plan.id != exclude_id)
        if not q.first():
            return slug
        slug = f"{base}-{counter}"
        counter += 1


def _attach_tools(db: Session, plan: Plan, tool_ids: list[int]):
    tools = db.query(Tool).filter(Tool.id.in_(tool_ids), Tool.is_affiliate.is_(False)).all()
    plan.tools = tools


@router.get("", response_model=list[PlanOut], dependencies=[Depends(require_tool_reader)])
def list_plans(db: Session = Depends(get_db)):
    return db.query(Plan).order_by(Plan.name).all()


@router.post("", response_model=PlanOut, status_code=201, dependencies=[Depends(require_main_admin)])
def create_plan(payload: PlanCreate, db: Session = Depends(get_db)):
    plan = Plan(
        slug=_unique_slug(db, payload.name),
        name=payload.name,
        description=payload.description,
        price=payload.price,
        duration_days=payload.duration_days,
        is_active=payload.is_active,
    )
    db.add(plan)
    db.flush()
    _attach_tools(db, plan, payload.tool_ids)
    db.commit()
    db.refresh(plan)
    return plan


@router.put("/{plan_id}", response_model=PlanOut, dependencies=[Depends(require_main_admin)])
def update_plan(plan_id: int, payload: PlanUpdate, db: Session = Depends(get_db)):
    plan = db.get(Plan, plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    data = payload.model_dump(exclude_unset=True)
    tool_ids = data.pop("tool_ids", None)
    if "name" in data and data["name"] != plan.name:
        plan.slug = _unique_slug(db, data["name"], exclude_id=plan.id)
    for field, value in data.items():
        setattr(plan, field, value)
    if tool_ids is not None:
        _attach_tools(db, plan, tool_ids)
    db.commit()
    db.refresh(plan)
    return plan


@router.delete("/{plan_id}", status_code=204, dependencies=[Depends(require_main_admin)])
def delete_plan(plan_id: int, db: Session = Depends(get_db)):
    plan = db.get(Plan, plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    db.delete(plan)
    db.commit()
