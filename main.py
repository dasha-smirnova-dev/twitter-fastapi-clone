import os

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import models
from app.database import engine
from app.routes import media, tweets, users

app = FastAPI(title="Microblog Service")

if os.getenv("TESTING") != "true":
    models.Base.metadata.create_all(bind=engine)

app.include_router(users.router)
app.include_router(tweets.router)
app.include_router(media.router)

if not os.path.exists("uploads"):
    os.makedirs("uploads")

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/")
def root():
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8003)
