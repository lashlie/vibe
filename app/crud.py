from sqlalchemy.orm import Session

from app import models
from app import schemas


def create_book(db: Session, book: schemas.BookCreate) -> models.Book:
    db_book = models.Book(**book.model_dump())

    db.add(db_book)
    db.commit()
    db.refresh(db_book)

    return db_book


def get_book(db: Session, book_id: int) -> models.Book | None:
    return (
        db.query(models.Book)
        .filter(models.Book.id == book_id)
        .first()
    )


def get_books(db: Session) -> list[models.Book]:
    return db.query(models.Book).all()


def update_book(
    db: Session,
    book_id: int,
    book: schemas.BookUpdate,
) -> models.Book | None:
    db_book = get_book(db, book_id)

    if db_book is None:
        return None

    for field, value in book.model_dump().items():
        setattr(db_book, field, value)

    db.commit()
    db.refresh(db_book)

    return db_book


def delete_book(db: Session, book_id: int) -> models.Book | None:
    db_book = get_book(db, book_id)

    if db_book is None:
        return None

    db.delete(db_book)
    db.commit()

    return db_book


def search_books_by_title(
    db: Session,
    title: str,
) -> list[models.Book]:
    return (
        db.query(models.Book)
        .filter(models.Book.title.ilike(f"%{title}%"))
        .all()
    )


def search_books_by_author(
    db: Session,
    author: str,
) -> list[models.Book]:
    return (
        db.query(models.Book)
        .filter(models.Book.author.ilike(f"%{author}%"))
        .all()
    )