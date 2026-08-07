from datetime import datetime
from typing import Literal

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field


CURRENT_YEAR = datetime.now().year


class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=100)
    year: int | None = Field(
        default=None,
        ge=0,
        le=CURRENT_YEAR,
    )
    isbn: str | None = Field(
        default=None,
        max_length=20,
    )


class BookCreate(BookBase):
    pass


class BookUpdate(BookBase):
    pass


class Book(BookBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    full_name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., max_length=100)
    role: Literal["admin", "member"] = "member"


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)


class User(UserBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None


class LoanCreate(BaseModel):
    user_id: int
    book_id: int


class Loan(BaseModel):
    id: int
    user_id: int
    book_id: int

    loan_date: datetime
    due_date: datetime
    return_date: datetime | None

    model_config = ConfigDict(from_attributes=True)


class LoanReturn(BaseModel):
    loan_id: int
    return_date: datetime