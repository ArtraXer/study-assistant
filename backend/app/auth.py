from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.limits import ai_global_limiter, ai_user_limiter, register_limiter
from app.models import User
from app.schemas import Token, UserCreate, UserOut
from app.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    user_id = decode_access_token(token)
    user = db.get(User, user_id) if user_id is not None else None

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Credenciales no válidas.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def limited_user(user: User = Depends(get_current_user)) -> User:
    """Como get_current_user, pero cuenta la petición contra los límites de uso de IA."""
    user_key = f"user:{user.id}"

    ai_user_limiter.check(user_key)
    ai_global_limiter.check("global")

    ai_user_limiter.record(user_key)
    ai_global_limiter.record("global")

    return user


@router.post("/register", response_model=UserOut, status_code=201)
def register(body: UserCreate, request: Request, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "desconocida"

    register_limiter.check(client_ip)
    register_limiter.record(client_ip)

    email = body.email.lower()

    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(
            status_code=409,
            detail="Ya existe una cuenta con ese correo.",
        )

    user = User(email=email, password_hash=hash_password(body.password))
    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == form.username.lower()))

    if user is None or not verify_password(form.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Correo o contraseña incorrectos.",
        )

    return Token(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserOut)
def read_me(user: User = Depends(get_current_user)):
    return user