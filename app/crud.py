from datetime import datetime
from datetime import timedelta

from sqlalchemy.orm import Session

from app import models
from app import schemas
from app import security

from app.exceptions import BusinessException
from app.logging_config import logger


def create_book(db: Session, book: schemas.BookCreate) -> models.Book:
    db_book = models.Book(**book.model_dump())

    db.add(db_book)
    db.commit()
    db.refresh(db_book)

    logger.info(
        "Book created: %s",
        db_book.title,
    )
    
    return db_book


def get_book(
    db: Session,
    book_id: int,
) -> models.Book:

    book = (
        db.query(models.Book)
        .filter(models.Book.id == book_id)
        .first()
    )

    if book is None:
        raise BusinessException(
            404,
            "Book not found",
        )

    return book


def get_books(db: Session) -> list[models.Book]:
    return db.query(models.Book).all()


def update_book(
    db: Session,
    book_id: int,
    book: schemas.BookUpdate,
) -> models.Book:

    db_book = get_book(
        db,
        book_id,
    )

    for field, value in book.model_dump().items():
        setattr(db_book, field, value)

    db.commit()
    db.refresh(db_book)

    logger.info(
        "Book updated: %s",
        db_book.title,
    )
    
    return db_book


def delete_book(
    db: Session,
    book_id: int,
) -> models.Book:

    db_book = get_book(
        db,
        book_id,
    )

    active_loan = (
        db.query(models.Loan)
        .filter(
            models.Loan.book_id == book_id,
            models.Loan.return_date.is_(None),
        )
        .first()
    )

    if active_loan is not None:
        raise BusinessException(
            400,
            "Book has an active loan",
        )

    db.delete(db_book)
    db.commit()
    logger.info(
        "Book deleted: %s",
        db_book.title,
    )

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

    hashed_password = security.hash_password(user.password)

    db_user = models.User(
        username=user.username,
        full_name=user.full_name,
        email=user.email,
        password_hash=hashed_password,
        role=user.role,
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    logger.info(
        "User created: %s",
        db_user.username,
    )

    return db_user


def get_user(
    db: Session,
    user_id: int,
) -> models.User:

    user = (
        db.query(models.User)
        .filter(models.User.id == user_id)
        .first()
    )

    if user is None:
        raise BusinessException(
            404,
            "User not found",
        )

    return user


def get_users(
    db: Session,
) -> list[models.User]:

    return db.query(models.User).all()


def delete_user(
    db: Session,
    user_id: int,
) -> models.User:

    user = get_user(
        db,
        user_id,
    )

    active_loan = (
        db.query(models.Loan)
        .filter(
            models.Loan.user_id == user_id,
            models.Loan.return_date.is_(None),
        )
        .first()
    )

    if active_loan is not None:
        raise BusinessException(
            400,
            "User has active loans",
        )

    db.delete(user)
    db.commit()
    logger.info(
        "User deleted: %s",
        user.username,
    )
    
    return user


def get_user_by_username(
    db: Session,
    username: str,
):
    return (
        db.query(models.User)
        .filter(models.User.username == username)
        .first()
    )


def authenticate_user(
    db: Session,
    username: str,
    password: str,
) -> models.User | None:

    user = get_user_by_username(
        db,
        username,
    )

    if user is None:
        return None

    if not security.verify_password(
        password,
        user.password_hash,
    ):
        return None

    return user


def create_loan(
    db: Session,
    loan: schemas.LoanCreate,
) -> models.Loan:

    get_user(
        db,
        loan.user_id,
    )

    get_book(
        db,
        loan.book_id,
    )

    active_user_loans = (
        db.query(models.Loan)
        .filter(
            models.Loan.user_id == loan.user_id,
            models.Loan.return_date.is_(None),
        )
        .count()
    )

    if active_user_loans >= 3:
        raise BusinessException(
            400,
            "User loan limit reached",
        )

    active_loan = (
        db.query(models.Loan)
        .filter(
            models.Loan.book_id == loan.book_id,
            models.Loan.return_date.is_(None),
        )
        .first()
    )

    if active_loan is not None:
        raise BusinessException(
            400,
            "Book is already on loan",
        )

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

    logger.info(
        "Loan created (user=%s, book=%s)",
        loan.user_id,
        loan.book_id,
    )

    return db_loan


def return_loan(
    db: Session,
    loan_id: int,
) -> models.Loan:

    loan = (
        db.query(models.Loan)
        .filter(models.Loan.id == loan_id)
        .first()
    )

    if loan is None:
        raise BusinessException(
            404,
            "Loan not found",
        )

    if loan.return_date is not None:
        raise BusinessException(
            400,
            "Loan has already been returned",
        )

    loan.return_date = datetime.now()

    db.commit()
    db.refresh(loan)

    logger.info(
        "Loan returned: %s",
        loan.id,
    )

    return loan


def get_active_loans(
    db: Session,
) -> list[models.Loan]:

    return (
        db.query(models.Loan)
        .filter(models.Loan.return_date.is_(None))
        .all()
    )