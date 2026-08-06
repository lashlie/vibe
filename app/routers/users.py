from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from sqlalchemy.orm import Session
from typing import Annotated

from app import crud
from app import schemas
from app.dependencies import get_db

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

NOT_FOUND_RESPONSE = {
    404: {
        "description": "User not found",
    }
}

@router.post("/", response_model=schemas.User, status_code=201)
def create_user(
    user: schemas.UserCreate,
    db: Annotated[Session, Depends(get_db)],
):
    return crud.create_user(db, user)


@router.get("/", response_model=list[schemas.User])
def read_users(
    db: Annotated[Session, Depends(get_db)],
):
    return crud.get_users(db)


@router.get(
    "/{user_id}",
    response_model=schemas.User,
    responses=NOT_FOUND_RESPONSE,
)
def read_user(
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
):
    user = crud.get_user(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return user