from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app import crud
from app import schemas
from app.dependencies import get_db

router = APIRouter(
    prefix="/books",
    tags=["Books"],
)


@router.post("/", response_model=schemas.Book, status_code=201)
def create_book(
    book: schemas.BookCreate,
    db: Session = Depends(get_db),
):
    return crud.create_book(db, book)


@router.get("/", response_model=list[schemas.Book])
def read_books(
    db: Session = Depends(get_db),
):
    return crud.get_books(db)


@router.get("/search/title", response_model=list[schemas.Book])
def search_by_title(
    title: str,
    db: Session = Depends(get_db),
):
    return crud.search_books_by_title(
        db,
        title,
    )


@router.get("/search/author", response_model=list[schemas.Book])
def search_by_author(
    author: str,
    db: Session = Depends(get_db),
):
    return crud.search_books_by_author(
        db,
        author,
    )


@router.get("/{book_id}", response_model=schemas.Book)
def read_book(
    book_id: int,
    db: Session = Depends(get_db),
):
    book = crud.get_book(db, book_id)

    if book is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found",
        )

    return book


@router.put("/{book_id}", response_model=schemas.Book)
def update_book(
    book_id: int,
    book: schemas.BookUpdate,
    db: Session = Depends(get_db),
):
    updated_book = crud.update_book(
        db,
        book_id,
        book,
    )

    if updated_book is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found",
        )

    return updated_book


@router.delete("/{book_id}", response_model=schemas.Book)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
):
    deleted_book = crud.delete_book(db, book_id)

    if deleted_book is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found",
        )

    return deleted_book