from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from sqlalchemy.orm import Session
from typing import Annotated

from app import crud
from app import schemas
from app.dependencies import get_db

router = APIRouter(
    prefix="/loans",
    tags=["Loans"],
)

LOAN_RESPONSES = {
    400: {
        "description": "Book is already on loan",
    },
    404: {
        "description": "User or book not found",
    },
}

RETURN_RESPONSES = {
    400: {
        "description": "Book is not currently on loan",
    },
}

@router.post("/", response_model=schemas.Loan, status_code=201)
def create_loan(
    loan: schemas.LoanCreate,
    db: Annotated[Session, Depends(get_db)],
):
    result = crud.create_loan(db, loan)

    if result == "USER_NOT_FOUND":
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    if result == "BOOK_NOT_FOUND":
        raise HTTPException(
            status_code=404,
            detail="Book not found",
        )

    if result == "BOOK_ALREADY_LOANED":
        raise HTTPException(
            status_code=400,
            detail="Book is already on loan",
        )

    return result


@router.post("/{loan_id}/return", response_model=schemas.LoanReturn, responses=RETURN_RESPONSES)
def return_loan(
    loan_id: int,
    db: Annotated[Session, Depends(get_db)],
):
    loan = crud.return_loan(db, loan_id)

    if loan is None:
        raise HTTPException(
            status_code=400,
            detail="Book is not currently on loan",
        )

    return schemas.LoanReturn(
        loan_id=loan.id,
        return_date=loan.return_date,
    )


@router.get(
    "/active",
    response_model=list[schemas.Loan],
)
def read_active_loans(
    db: Annotated[Session, Depends(get_db)],
):
    return crud.get_active_loans(db)