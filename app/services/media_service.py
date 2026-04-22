from sqlalchemy.orm import Session

from app.models import Media


def create_media(db: Session, file_path: str) -> Media:
    """
    Создаёт запись медиа в БД
    """
    media = Media(file_path=file_path)
    db.add(media)
    db.commit()
    db.refresh(media)
    return media
