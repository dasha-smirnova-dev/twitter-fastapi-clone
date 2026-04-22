CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR NOT NULL,
    api_key VARCHAR NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS tweets (
    id SERIAL PRIMARY KEY,
    content TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS follows (
    follower_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    following_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    PRIMARY KEY (follower_id, following_id),
    CHECK (follower_id <> following_id)
);

CREATE TABLE IF NOT EXISTS likes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    tweet_id INTEGER NOT NULL REFERENCES tweets(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS medias (
    id SERIAL PRIMARY KEY,
    file_path TEXT NOT NULL,
    tweet_id INTEGER REFERENCES tweets(id) ON DELETE CASCADE
);

INSERT INTO users (id, username, api_key)
VALUES
    (1, 'Alice', 'alice-api-key-123'),
    (2, 'Bob', 'bob-api-key-456'),
    (3, 'Charlie', 'charlie-api-key-789'),
    (4, 'test', 'test')
ON CONFLICT (id) DO NOTHING;

INSERT INTO tweets (content, user_id)
VALUES
    ('Hello world!', 1),
    ('FastAPI is awesome!', 2),
    ('Beautiful day!', 3)
ON CONFLICT (id) DO NOTHING;

INSERT INTO follows (follower_id, following_id)
VALUES
    (1,2),
    (2,3),
    (3,1)
ON CONFLICT DO NOTHING;