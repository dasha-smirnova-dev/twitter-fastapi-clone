from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas.tweet import (BaseResponse, TweetCreateRequest,
                               TweetCreateResponse, TweetsResponse)
from app.services import tweet_service

router = APIRouter()


@router.post("/api/tweets", response_model=TweetCreateResponse)
def create_new_tweets(
    data: TweetCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Создать новый твит"""

    tweet = tweet_service.create_tweet(
        db, current_user, data.tweet_data, data.tweet_media_ids
    )

    return {"result": True, "tweet_id": tweet.id}


@router.delete("/api/tweets/{tweet_id}", response_model=BaseResponse)
def delete_tweets(
    tweet_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Удалить твит"""

    tweet = tweet_service.delete_tweet(db, tweet_id, current_user)

    if not tweet:
        raise HTTPException(status_code=404, detail="Tweet not found")

    if tweet.owner.id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Cannot delete another user's tweet"
        )

    return {"result": True}


@router.post("/api/tweets/{tweet_id}/likes", response_model=BaseResponse)
def like_on_tweet(
    tweet_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Лайкнуть твит"""

    result = tweet_service.like_tweet(db, tweet_id, current_user)

    if result is None:
        raise HTTPException(status_code=404, detail="Tweet not found")

    return {"result": True}


@router.delete("/api/tweets/{tweet_id}/likes", response_model=BaseResponse)
def delete_likes(
    tweet_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Убрать лайк"""

    result = tweet_service.unlike_tweet(db, tweet_id, current_user)

    if result is None:
        raise HTTPException(status_code=404, detail="Like not found")

    return {"result": True}


@router.get("/api/tweets", response_model=TweetsResponse)
def get_tweets(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    """Получить ленту твитов"""

    tweets = tweet_service.get_feed(db, current_user)
    result = []

    for tweet in tweets:
        result.append(
            {
                "id": tweet.id,
                "content": tweet.content,
                "attachments": [f"/api/medias/{media.id}" for media in tweet.medias],
                "author": {"id": tweet.owner.id, "name": tweet.owner.username},
                "likes": [
                    {"user_id": like.user.id, "name": like.user.username}
                    for like in tweet.likes
                ],
            }
        )

    return {"result": True, "tweets": result}
