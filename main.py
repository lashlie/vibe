from fastapi import FastAPI

from app.database import Base
from app.database import engine
from app.routers import books

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(books.router)


@app.get("/")
def read_root():
    return {"message": "Library API is running"}