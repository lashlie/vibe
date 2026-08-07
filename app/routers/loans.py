from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session
from typing import Annotated

from app import crud
from app import models
from app import schemas
from app.dependencies import get_db
from app.security import get_current_user
from app.security import require_admin

router = APIRouter(
    prefix="/loans",
    tags=["Loans"],
)


@router.post("/", response_model=schemas.Loan, status_code=201)
def create_loan(
    loan: schemas.LoanCreate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[models.User, Depends(require_admin)],
):
    return crud.create_loan(db, loan)


@router.post(
    "/{loan_id}/return",
    response_model=schemas.LoanReturn,
)
def return_loan(
    loan_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[models.User, Depends(require_admin)],
):
    loan = crud.return_loan(db, loan_id)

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
    current_user: Annotated[
        models.User,
        Depends(get_current_user),
    ],
):
    loans = crud.get_active_loans(db)

    if current_user.role == "admin":
        return loans

    return [
        loan
        for loan in loans
        if loan.user_id == current_user.id
    ]