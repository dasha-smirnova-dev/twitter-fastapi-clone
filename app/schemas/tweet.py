from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from app.schemas.user import LikeSchema, SimpleUserSchema


class TweetCreateRequest(BaseModel):
    tweet_data: str
    tweet_media_ids: Optional[List[int]] = None


class TweetSchema(BaseModel):
    id: int
    content: str
    attachments: List[str] = []
    author: SimpleUserSchema
    likes: List[LikeSchema] = []

    model_config = ConfigDict(from_attributes=True)


class TweetsResponse(BaseModel):
    result: bool
    tweets: List[TweetSchema]


class BaseResponse(BaseModel):
    result: bool


class TweetCreateResponse(BaseModel):
    result: bool
    tweet_id: int
