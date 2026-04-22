from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models import Like, Media, Tweet, User


def create_tweet(db: Session, user, content: str, media_ids=None):
    tweet = Tweet(content=content, owner=user)
    db.add(tweet)
    db.flush()

    if media_ids:
        medias = db.query(Media).filter(Media.id.in_(media_ids)).all()
        for media in medias:
            media.tweet_id = tweet.id

    db.commit()
    db.refresh(tweet)
    return tweet


def delete_tweet(db: Session, tweet_id: int, user: User):

    tweet = db.query(Tweet).filter(Tweet.id == tweet_id, Tweet.owner == user).first()

    if not tweet:
        return None

    db.delete(tweet)
    db.commit()

    return tweet


def like_tweet(db: Session, tweet_id: int, user: User):

    tweet = db.query(Tweet).filter(Tweet.id == tweet_id).first()

    if not tweet:
        return None

    like = (
        db.query(Like)
        .filter(Like.user_id == user.id, Like.tweet_id == tweet_id)
        .first()
    )

    if like:
        return True

    like = Like(user=user, tweet=tweet)

    db.add(like)
    db.commit()

    return True


def unlike_tweet(db: Session, tweet_id: int, user: User):

    like = (
        db.query(Like)
        .filter(Like.user_id == user.id, Like.tweet_id == tweet_id)
        .first()
    )

    if not like:
        return None

    db.delete(like)
    db.commit()

    return True


def get_feed(db: Session, user: User):

    users_ids = [u.id for u in user.following]
    users_ids.append(user.id)

    tweets = (
        db.query(Tweet)
        .options(
            joinedload(Tweet.medias),
            joinedload(Tweet.likes).joinedload(Like.user),
            joinedload(Tweet.owner),
        )
        .outerjoin(Like)
        .filter(Tweet.user_id.in_(users_ids))
        .group_by(Tweet.id)
        .order_by(func.count(Like.id).desc())
    ).all()

    return tweets
