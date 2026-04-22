import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Media, User
from app.services import media_service

router = APIRouter()
UPLOAD_DIR = Path("uploads")


def _validate_image_upload(file: UploadFile) -> None:
    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Только изображения")


def _build_unique_media_path(filename: str) -> Path:
    file_extension = Path(filename).suffix
    return UPLOAD_DIR / f"{uuid.uuid4()}{file_extension}"


@router.post("/api/medias")
async def upload_media(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        _validate_image_upload(file)

        file_path = _build_unique_media_path(file.filename)
        content = await file.read()

        file_path.parent.mkdir(exist_ok=True)
        with open(file_path, "wb") as buffer:
            buffer.write(content)

        media = media_service.create_media(db, str(file_path))

        return {"result": True, "media_id": media.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/medias/{media_id}")
async def get_media(
    media_id: int,
    db: Session = Depends(get_db),
) -> FileResponse:
    """Выдача медиафайла по его идентификатору."""

    media = db.query(Media).filter(Media.id == media_id).first()
    if not media:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Media not found",
        )

    if not os.path.exists(media.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Media file not found on disk",
        )

    return FileResponse(path=media.file_path)
