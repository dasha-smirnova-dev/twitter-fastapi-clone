from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User


def get_current_user(api_key: str = Header(...), db: Session = Depends(get_db)) -> User:

    user = db.query(User).filter(User.api_key == api_key).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail={
                "result": False,
                "error_type": "auth_error",
                "error_message": "Invalid API Key",
            },
        )

    return user
