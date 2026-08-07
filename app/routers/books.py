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
    prefix="/books",
    tags=["Books"],
)


@router.post("/", response_model=schemas.Book, status_code=201)
def create_book(
    book: schemas.BookCreate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[models.User, Depends(require_admin)]
):
    return crud.create_book(db, book)


@router.get("/", response_model=list[schemas.Book])
def read_books(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[models.User, Depends(require_admin)]
):
    return crud.get_books(db)


@router.get("/search/title", response_model=list[schemas.Book])
def search_by_title(
    title: str,
    db: Annotated[Session, Depends(get_db)],
):
    return crud.search_books_by_title(db, title)


@router.get("/search/author", response_model=list[schemas.Book])
def search_by_author(
    author: str,
    db: Annotated[Session, Depends(get_db)],
):
    return crud.search_books_by_author(db, author)


@router.get("/{book_id}", response_model=schemas.Book)
def read_book(
    book_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[models.User, Depends(require_admin)]
):
    return crud.get_book(db, book_id)


@router.put("/{book_id}", response_model=schemas.Book)
def update_book(
    book_id: int,
    book: schemas.BookUpdate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[models.User, Depends(require_admin)]
):
    return crud.update_book(
        db,
        book_id,
        book,
    )


@router.delete("/{book_id}", response_model=schemas.Book)
def delete_book(
    book_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[models.User, Depends(require_admin)]
):
    return crud.delete_book(db, book_id)