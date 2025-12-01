from datetime import datetime, timedelta
from typing import Annotated, Tuple
from fastapi import Depends, HTTPException, Header, status
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from config import Config
from .. import models, schemas
from ..database import get_db


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _hash_password(password: str) -> str:
    return pwd_context.hash(password)


def _verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def _create_token(data: dict, expires_delta: timedelta) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    return jwt.encode(
        to_encode,
        Config.JWT_SECRET_KEY,
        algorithm=Config.JWT_ALGORITHM,
    )


def signup(req: schemas.UserCreate, db: Session) -> models.User:
    existing_user = (
        db.query(models.User).filter(models.User.email == req.email).first()
    )
    if existing_user:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "Email is already registered"
        )

    new_user = models.User(
        name=req.name,
        email=req.email,
        hashed_password=_hash_password(req.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def login(req: schemas.UserLogin, db: Session) -> dict:
    user = db.query(models.User).filter(models.User.email == req.email).first()
    if not user or not _verify_password(req.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials")

    access_token = _create_token(
        {
            "id": user.id,
            "email": user.email,
            "role": user.role,
            "type": "access",
        },
        timedelta(minutes=Config.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    refresh_token = _create_token(
        {
            "id": user.id,
            "type": "refresh",
        },
        timedelta(days=Config.REFRESH_TOKEN_EXPIRE_DAYS),
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }
def _decode_authorization_token(token: str) -> dict:
    try:
        return jwt.decode(
            token,
            Config.JWT_SECRET_KEY,
            algorithms=[Config.JWT_ALGORITHM],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token expired")
    except JWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token")


def _extract_token(authorization: str | None) -> str:
    if not authorization:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Authorization not found")

    parts = authorization.split()
    if len(parts) == 2:
        scheme, token = parts
        if scheme.lower() != "bearer":
            raise HTTPException(
                status.HTTP_401_UNAUTHORIZED, "Invalid authorization scheme"
            )
        return token

    if len(parts) == 1:
        return parts[0]

    raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid authorization header")


def _authenticated(authorization: str = Header(None, alias="Authorization")):
    token = _extract_token(authorization)
    _decode_authorization_token(token)
    return True


def _authenticated_user(
    db: Session = Depends(get_db),
    authorization: str = Header(None, alias="Authorization"),
) -> Tuple[models.User, Session]:
    token = _extract_token(authorization)
    payload = _decode_authorization_token(token)
    user_id = payload.get("id")
    if not user_id:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token payload")

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid user")

    return user, db

def _is_authorized_for(roles: list):
    def _is_authorized(user_db: authenticated_user):
        user, db = user_db
        if user.role not in roles:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Unauthorized")
        return user, db

    return _is_authorized


is_authorized_for = lambda _roles: Annotated[
Tuple[models.User, Session], Depends(_is_authorized_for(_roles))
]


is_authorized = Annotated[bool, Depends(_authenticated)]
authenticated_user = Annotated[Tuple[models.User, Session], Depends(_authenticated_user)]