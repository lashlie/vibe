from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from sqlalchemy.orm import Session
from typing import Annotated

from app import crud
from app import schemas
from app.dependencies import get_db
from app.security import create_access_token
from app.logging_config import logger

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)

UNAUTHORIZED_RESPONSE = {
    401: {
        "description": "Invalid username or password",
    },
}

@router.post(
    "/login",
    responses=UNAUTHORIZED_RESPONSE,
)
def login(
    credentials: schemas.LoginRequest,
    db: Annotated[Session, Depends(get_db)],
):
    user = crud.authenticate_user(
        db,
        credentials.username,
        credentials.password,
    )
    
    if user is None:
        logger.warning(
            "Failed login attempt: %s",
            credentials.username,
        )
        
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
        )

    logger.info(
        "Successful login: %s",
        user.username,
    )

    access_token = create_access_token(
        {
            "sub": user.username,
            "role": user.role,
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }