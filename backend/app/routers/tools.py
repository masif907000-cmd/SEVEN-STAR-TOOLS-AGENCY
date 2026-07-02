from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.tool import Tool
from app.schemas.tool import ToolOut

router = APIRouter(prefix="/api/tools", tags=["tools"])


@router.get("", response_model=list[ToolOut])
def list_tools(category: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Tool).filter(Tool.is_active.is_(True))
    if category:
        query = query.filter(Tool.category == category)
    return query.order_by(Tool.name).all()


@router.get("/{tool_id}", response_model=ToolOut)
def get_tool(tool_id: int, db: Session = Depends(get_db)):
    tool = db.get(Tool, tool_id)
    if not tool or not tool.is_active:
        raise HTTPException(status_code=404, detail="Tool not found")
    return tool
