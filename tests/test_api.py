import io


def test_create_and_like_tweet(client, test_headers):
    response = client.post(
        "/api/tweets",
        headers=test_headers,
        json={"tweet_data": "Hello, test!", "tweet_media_ids": []},
    )
    assert response.status_code == 200
    print(response.json())


def test_upload_media(client, test_headers):
    file_content = b"fake image data"
    files = {"file": ("test.jpg", io.BytesIO(file_content), "image/jpeg")}

    response = client.post("/api/medias", headers=test_headers, files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert "media_id" in data


def test_create_tweet_with_media(client, test_headers):
    file_content = b"fake image data"
    files = {"file": ("test_image.jpg", io.BytesIO(file_content), "image/jpeg")}

    media_response = client.post("/api/medias", headers=test_headers, files=files)
    assert media_response.status_code == 200
    media_id = media_response.json()["media_id"]
    assert media_id is not None

    tweet_json = {
        "tweet_data": "Тестовый твит с картинкой",
        "tweet_media_ids": [media_id],
    }

    tweet_response = client.post("/api/tweets", headers=test_headers, json=tweet_json)
    assert tweet_response.status_code == 200
    tweet_id = tweet_response.json()["tweet_id"]
    assert tweet_id is not None

    feed_response = client.get("/api/tweets", headers=test_headers)
    assert feed_response.status_code == 200
    feed_data = feed_response.json()
    assert feed_data["result"] is True

    tweets = feed_data["tweets"]
    tweet = next((t for t in tweets if t["id"] == tweet_id), None)
    assert tweet is not None
    assert len(tweet["attachments"]) == 1
    assert "/api/medias/" in tweet["attachments"][0] 
