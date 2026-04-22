from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User, followers_table
from app.schemas.tweet import BaseResponse
from app.schemas.user import UserResponse, UserSchema

router = APIRouter()


@router.post("/api/users/{user_id}/follow", response_model=BaseResponse)
def toggle_follow(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Подписаться или отписаться от пользователя"""

    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot follow yourself")

    db.refresh(current_user)

    if user in current_user.following:
        current_user.following.remove(user)
        action = "unfollowed"

    else:
        current_user.following.append(user)
        action = "followed"

    db.commit()

    return {"result": True, "action": action}


@router.delete("/api/users/{user_id}/follow", response_model=BaseResponse)
def delete_follow(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Отписаться от пользователя"""
    follow_exists = db.execute(
        select(followers_table).where(
            (followers_table.c.follower_id == current_user.id)
            & (followers_table.c.following_id == user_id)
        )
    ).first()

    if not follow_exists:
        raise HTTPException(status_code=400, detail="Not following this user")

    db.execute(
        delete(followers_table).where(
            (followers_table.c.follower_id == current_user.id)
            & (followers_table.c.following_id == user_id)
        )
    )
    db.commit()
    return {"result": True}


@router.get("/api/users/me", response_model=UserResponse)
def get_active_user_profile(current_user: User = Depends(get_current_user)):
    """Получить профиль текущего пользователя"""
    return {"result": True, "user": UserSchema.from_orm(current_user)}


@router.get("/api/users/{user_id}", response_model=UserResponse)
def user_profile(user_id: int, db: Session = Depends(get_db)):
    """Получить профиль любого пользователя по ID"""
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"result": True, "user": UserSchema.from_orm(user)}
