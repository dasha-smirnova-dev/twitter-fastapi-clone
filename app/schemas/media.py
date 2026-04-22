from pydantic import BaseModel


class MediaSchema(BaseModel):
    id: int
    file_path: str

    class Config:
        from_attributes = True
