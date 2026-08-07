from fastapi import FastAPI

from app.database import Base
from app.database import engine
from app.exceptions import register_exception_handlers

from app.routers import auth
from app.routers import books
from app.routers import loans
from app.routers import users

app = FastAPI()

Base.metadata.create_all(bind=engine)

register_exception_handlers(app)

app.include_router(auth.router)
app.include_router(books.router)
app.include_router(users.router)
app.include_router(loans.router)


@app.get("/")
def read_root():
    return {"message": "Library API is running"}