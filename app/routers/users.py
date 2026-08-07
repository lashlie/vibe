from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session
from typing import Annotated

from app import crud
from app import models
from app import schemas
from app.dependencies import get_db
from app.security import require_admin

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.post("/", response_model=schemas.User, status_code=201)
def create_user(
    user: schemas.UserCreate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[models.User, Depends(require_admin)],
):
    return crud.create_user(db, user)


@router.get("/", response_model=list[schemas.User])
def read_users(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[models.User, Depends(require_admin)],
):
    return crud.get_users(db)


@router.get("/{user_id}", response_model=schemas.User)
def read_user(
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[models.User, Depends(require_admin)],
):
    return crud.get_user(db, user_id)