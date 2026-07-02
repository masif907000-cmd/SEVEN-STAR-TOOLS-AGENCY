from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_main_admin, require_reseller
from app.core.security import hash_password
from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.user import AdminCreate, AdminRoleUpdate, UserOut, UserRegister

router = APIRouter(prefix="/api/admin/users", tags=["admin-users"])


@router.get("", response_model=list[UserOut], dependencies=[Depends(require_reseller)])
def browse_users(role: UserRole | None = None, q: str | None = None, db: Session = Depends(get_db)):
    """Accessible to main_admin and super_admin (reseller needs user list for grant dropdown)."""
    query = db.query(User)
    if role:
        query = query.filter(User.role == role)
    if q:
        like = f"%{q}%"
        query = query.filter((User.username.ilike(like)) | (User.email.ilike(like)))
    return query.order_by(User.created_at.desc()).all()


@router.post("/create-user", response_model=UserOut, status_code=201, dependencies=[Depends(require_reseller)])
def create_plain_user(payload: UserRegister, db: Session = Depends(get_db)):
    """main_admin or super_admin can create a regular user account on behalf of a customer."""
    existing = db.query(User).filter(
        (User.username == payload.username) | (User.email == payload.email)
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username or email already registered")
    user = User(
        username=payload.username,
        email=payload.email,
        full_name=payload.full_name,
        password_hash=hash_password(payload.password),
        role=UserRole.user,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/admins", response_model=UserOut, status_code=201, dependencies=[Depends(require_main_admin)])
def create_admin(payload: AdminCreate, db: Session = Depends(get_db)):
    """Only main_admin can create admin accounts (tool_admin, super_admin, main_admin)."""
    if payload.role == UserRole.user:
        raise HTTPException(status_code=400, detail="Use /create-user to create user accounts")
    existing = db.query(User).filter(
        (User.username == payload.username) | (User.email == payload.email)
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username or email already registered")
    admin = User(
        username=payload.username,
        email=payload.email,
        full_name=payload.full_name,
        password_hash=hash_password(payload.password),
        role=payload.role,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


@router.put("/{user_id}/role", response_model=UserOut, dependencies=[Depends(require_main_admin)])
def update_role(user_id: int, payload: AdminRoleUpdate, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = payload.role
    db.commit()
    db.refresh(user)
    return user


@router.put("/{user_id}/deactivate", response_model=UserOut, dependencies=[Depends(require_main_admin)])
def deactivate_user(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
    db.commit()
    db.refresh(user)
    return user


@router.put("/{user_id}/activate", response_model=UserOut, dependencies=[Depends(require_main_admin)])
def activate_user(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = True
    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=204, dependencies=[Depends(require_main_admin)])
def delete_user(user_id: int, db: Session = Depends(get_db), current_admin: User = Depends(get_current_user)):
    if user_id == current_admin.id:
        raise HTTPException(status_code=400, detail="You cannot delete your own account")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
