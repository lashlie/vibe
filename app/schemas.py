from datetime import datetime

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