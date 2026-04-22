from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import User


def follow_user(db: Session, current_user: User, user_id: int):
    if current_user.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot follow yourself")

    user_to_follow = db.query(User).filter(User.id == user_id).first()

    if not user_to_follow:
        raise HTTPException(status_code=404, detail="User not found")

    current_user.following.append(user_to_follow)
    db.commit()

    return True


def unfollow_user(db: Session, current_user: User, user_id: int):

    user_to_follow = db.query(User).filter(User.id == user_id).first()

    if not user_to_follow:
        raise HTTPException(status_code=404, detail="User not found")

    if user_to_follow in current_user.following:
        current_user.following.remove(user_to_follow)
        db.commit()

    return True


def get_user_by_id(db: Session, user_id: int):

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user
