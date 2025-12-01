from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
# from repository.authentication import a
from .. import schemas
from event.database import get_db
from event.repository import authentication


router = APIRouter(tags=["Authentication"])


@router.post("/signup", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    return authentication.signup(payload, db)


@router.post("/login", response_model=schemas.Token)
def login(payload: schemas.UserLogin, db: Session = Depends(get_db)):
    return authentication.login(payload, db)


