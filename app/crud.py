from datetime import datetime
from datetime import timedelta
import hashlib
import os

from sqlalchemy.orm import Session

from app import models
from app import schemas


PBKDF2_ITERATIONS = 600000

def hash_password(password: str) -> str:
    salt = os.urandom(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        PBKDF2_ITERATIONS,
    )

    return (
        f"pbkdf2_sha256$"
        f"{PBKDF2_ITERATIONS}$"
        f"{salt.hex()}$"
        f"{password_hash.hex()}"
    )


def verify_password(password: str, stored_hash: str) -> bool:
    _, iterations, salt, password_hash = stored_hash.split("$")

    computed_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        int(iterations),
    )

    return computed_hash.hex() == password_hash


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

    active_loan = (
        db.query(models.Loan)
        .filter(
            models.Loan.book_id == book_id,
            models.Loan.return_date.is_(None),
        )
        .first()
    )

    if active_loan is not None:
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


def create_user(
    db: Session,
    user: schemas.UserCreate,
) -> models.User:

    user_data = user.model_dump()
    password = user_data.pop("password")

    db_user = models.User(
        **user_data,
        password_hash=hash_password(password),
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user


def get_user(
    db: Session,
    user_id: int,
) -> models.User | None:

    return (
        db.query(models.User)
        .filter(models.User.id == user_id)
        .first()
    )


def get_users(
    db: Session,
) -> list[models.User]:

    return db.query(models.User).all()


def delete_user(
    db: Session,
    user_id: int,
) -> models.User | None:

    user = get_user(db, user_id)

    if user is None:
        return None

    active_loan = (
        db.query(models.Loan)
        .filter(
            models.Loan.user_id == user_id,
            models.Loan.return_date.is_(None),
        )
        .first()
    )

    if active_loan is not None:
        return None

    db.delete(user)
    db.commit()

    return user


def create_loan(
    db: Session,
    loan: schemas.LoanCreate,
) -> models.Loan | str:

    user = get_user(db, loan.user_id)

    if user is None:
        return "USER_NOT_FOUND"

    book = get_book(db, loan.book_id)

    if book is None:
        return "BOOK_NOT_FOUND"

    active_loan = (
        db.query(models.Loan)
        .filter(
            models.Loan.book_id == loan.book_id,
            models.Loan.return_date.is_(None),
        )
        .first()
    )

    if active_loan is not None:
        return "BOOK_ALREADY_LOANED"

    loan_date = datetime.now()

    db_loan = models.Loan(
        user_id=loan.user_id,
        book_id=loan.book_id,
        loan_date=loan_date,
        due_date=loan_date + timedelta(days=14),
    )

    db.add(db_loan)
    db.commit()
    db.refresh(db_loan)

    return db_loan


def return_loan(
    db: Session,
    loan_id: int,
) -> models.Loan | None:

    loan = (
        db.query(models.Loan)
        .filter(models.Loan.id == loan_id)
        .first()
    )

    if loan is None:
        return None

    if loan.return_date is not None:
        return None

    loan.return_date = datetime.now()

    db.commit()
    db.refresh(loan)

    return loan


def get_active_loans(
    db: Session,
) -> list[models.Loan]:

    return (
        db.query(models.Loan)
        .filter(models.Loan.return_date.is_(None))
        .all()
    )