"""User management endpoints — ADMIN only for create, update role, deactivate."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import User, UserRole
from app.security.auth import get_current_user, require_roles, hash_password
from app.schemas.schemas import UserCreate, UserOut
from app.services.audit import log_event
from typing import List

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=UserOut, status_code=201, summary="Create user (ADMIN only)")
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN)),
):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    try:
        role = UserRole(payload.role)
    except ValueError:
        raise HTTPException(status_code=422, detail=f"Invalid role: {payload.role}")

    user = User(
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
        role=role,
        state_scope=payload.state_scope,
        district_scope=payload.district_scope,
    )
    db.add(user)
    db.flush()
    log_event(db, "CREATE", "User", user.id, current_user.id, new_value={"email": user.email, "role": role.value})
    db.commit()
    db.refresh(user)
    return user


@router.get("", response_model=List[UserOut], summary="List users (ADMIN only)")
def list_users(db: Session = Depends(get_db), current_user=Depends(require_roles(UserRole.ADMIN))):
    return db.query(User).all()


@router.get("/{user_id}", response_model=UserOut, summary="Get user by ID")
def get_user(user_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    if current_user.role != UserRole.ADMIN and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/{user_id}/deactivate", response_model=UserOut, summary="Deactivate user (ADMIN only)")
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN)),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot deactivate yourself")
    user.is_active = False
    log_event(db, "DEACTIVATE", "User", user_id, current_user.id)
    db.commit()
    db.refresh(user)
    return user
