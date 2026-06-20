"""User management routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..database import get_db
from ..models import User
from ..auth import get_current_user, get_current_admin

router = APIRouter()


@router.get("/")
async def list_users(
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """List all users (admin only)."""
    total = db.query(User).count()
    users = db.query(User).offset((page - 1) * limit).limit(limit).all()
    return {"users": [u.to_dict() for u in users], "total": total, "page": page, "limit": limit}


@router.get("/{user_id}")
async def get_user(user_id: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(status_code=404, detail="User not found")
    return user.to_dict()


class UpdateUserRequest(BaseModel):
    full_name: str = None
    avatar_url: str = None


@router.patch("/me")
async def update_me(
    req: UpdateUserRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if req.full_name is not None: current_user.full_name = req.full_name
    if req.avatar_url is not None: current_user.avatar_url = req.avatar_url
    db.commit(); db.refresh(current_user)
    return current_user.to_dict()
