from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api import deps
from app.db.models.user import User as UserModel
from app.schemas.user import User, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=User)
def read_user_me(current_user: UserModel = Depends(deps.get_current_user)) -> UserModel:
    return current_user


@router.patch("/me", response_model=User)
def update_user_me(
    *,
    db: Session = Depends(deps.get_db_session),
    current_user: UserModel = Depends(deps.get_current_user),
    user_update: UserUpdate,
) -> UserModel:
    if user_update.full_name is not None:
        current_user.full_name = user_update.full_name
    if user_update.bio is not None:
        current_user.bio = user_update.bio

    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user
