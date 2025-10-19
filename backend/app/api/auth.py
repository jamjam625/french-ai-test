from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api import deps
from app.schemas.user import Token, User, UserCreate
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=User, status_code=201)
def register_user(
    *,
    db: Session = Depends(deps.get_db_session),
    user_in: UserCreate,
) -> User:
    return auth_service.register_user(db, user_in)


@router.post("/login", response_model=Token)
def login(
    *,
    db: Session = Depends(deps.get_db_session),
    form_data: OAuth2PasswordRequestForm = Depends(),
) -> Token:
    return auth_service.create_login_token(db, email=form_data.username, password=form_data.password)
