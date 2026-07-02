from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import require_tool_manager, require_tool_reader
from app.core.utils import slugify
from app.database import get_db
from app.models.tool import Tool
from app.schemas.tool import ToolCreate, ToolOut, ToolUpdate

router = APIRouter(prefix="/api/admin/tools", tags=["admin-tools"])


def _unique_slug(db: Session, name: str, exclude_id: int | None = None) -> str:
    base = slugify(name) or "tool"
    slug = base
    counter = 2
    while True:
        query = db.query(Tool).filter(Tool.slug == slug)
        if exclude_id:
            query = query.filter(Tool.id != exclude_id)
        if not query.first():
            return slug
        slug = f"{base}-{counter}"
        counter += 1


@router.get("", response_model=list[ToolOut], dependencies=[Depends(require_tool_reader)])
def list_all_tools(db: Session = Depends(get_db)):
    """Readable by main_admin + super_admin (reseller needs this for the grant dropdown)."""
    return db.query(Tool).order_by(Tool.name).all()


@router.post("", response_model=ToolOut, status_code=201, dependencies=[Depends(require_tool_manager)])
def create_tool(payload: ToolCreate, db: Session = Depends(get_db)):
    tool = Tool(**payload.model_dump(), slug=_unique_slug(db, payload.name))
    db.add(tool)
    db.commit()
    db.refresh(tool)
    return tool


@router.put("/{tool_id}", response_model=ToolOut, dependencies=[Depends(require_tool_manager)])
def update_tool(tool_id: int, payload: ToolUpdate, db: Session = Depends(get_db)):
    tool = db.get(Tool, tool_id)
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    data = payload.model_dump(exclude_unset=True)
    if "name" in data and data["name"] != tool.name:
        tool.slug = _unique_slug(db, data["name"], exclude_id=tool.id)
    for field, value in data.items():
        setattr(tool, field, value)
    db.commit()
    db.refresh(tool)
    return tool


@router.delete("/{tool_id}", status_code=204, dependencies=[Depends(require_tool_manager)])
def delete_tool(tool_id: int, db: Session = Depends(get_db)):
    tool = db.get(Tool, tool_id)
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    db.delete(tool)
    db.commit()
