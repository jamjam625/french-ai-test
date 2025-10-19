from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api import deps
from app.db.models.memolink_card import MemoLinkCard
from app.db.models.user import User
from app.schemas.srs import (
    MemoLinkCardCreate,
    MemoLinkCardInDB,
    MemoLinkCardUpdate,
    MemoLinkReviewCreate,
    MemoLinkReviewResult,
    MemoLinkReviewLogInDB,
)
from app.srs import review_card

router = APIRouter(prefix="/cards", tags=["srs"])


def _get_card_owned_by_user(
    *, db: Session, current_user: User, card_id: int
) -> MemoLinkCard:
    card = (
        db.query(MemoLinkCard)
        .filter(MemoLinkCard.id == card_id, MemoLinkCard.user_id == current_user.id)
        .first()
    )
    if card is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Card not found")
    return card


@router.post("/", response_model=MemoLinkCardInDB, status_code=status.HTTP_201_CREATED)
def create_card(
    *,
    db: Session = Depends(deps.get_db_session),
    current_user: User = Depends(deps.get_current_user),
    card_in: MemoLinkCardCreate,
) -> MemoLinkCard:
    card = MemoLinkCard(
        user_id=current_user.id,
        prompt=card_in.prompt,
        response=card_in.response,
        extra=card_in.extra or {},
        suspended=card_in.suspended,
    )
    db.add(card)
    db.commit()
    db.refresh(card)
    return card


@router.get("/", response_model=list[MemoLinkCardInDB])
def list_cards(
    *,
    db: Session = Depends(deps.get_db_session),
    current_user: User = Depends(deps.get_current_user),
    include_suspended: bool = False,
) -> list[MemoLinkCard]:
    query = db.query(MemoLinkCard).filter(MemoLinkCard.user_id == current_user.id)
    if not include_suspended:
        query = query.filter(MemoLinkCard.suspended.is_(False))
    return query.order_by(MemoLinkCard.due.asc()).all()


@router.get("/due", response_model=list[MemoLinkCardInDB])
def list_due_cards(
    *,
    db: Session = Depends(deps.get_db_session),
    current_user: User = Depends(deps.get_current_user),
    limit: int = 20,
) -> list[MemoLinkCard]:
    now = datetime.utcnow()
    query = (
        db.query(MemoLinkCard)
        .filter(
            MemoLinkCard.user_id == current_user.id,
            MemoLinkCard.suspended.is_(False),
            MemoLinkCard.due <= now,
        )
        .order_by(MemoLinkCard.due.asc())
    )
    if limit > 0:
        query = query.limit(limit)
    return query.all()


@router.get("/{card_id}", response_model=MemoLinkCardInDB)
def get_card(
    *,
    db: Session = Depends(deps.get_db_session),
    current_user: User = Depends(deps.get_current_user),
    card_id: int,
) -> MemoLinkCard:
    return _get_card_owned_by_user(db=db, current_user=current_user, card_id=card_id)


@router.patch("/{card_id}", response_model=MemoLinkCardInDB)
def update_card(
    *,
    db: Session = Depends(deps.get_db_session),
    current_user: User = Depends(deps.get_current_user),
    card_id: int,
    card_in: MemoLinkCardUpdate,
) -> MemoLinkCard:
    card = _get_card_owned_by_user(db=db, current_user=current_user, card_id=card_id)

    update_data = card_in.dict(exclude_unset=True)
    if "extra" in update_data and update_data["extra"] is None:
        update_data["extra"] = {}
    for field, value in update_data.items():
        setattr(card, field, value)

    db.add(card)
    db.commit()
    db.refresh(card)
    return card


@router.post("/{card_id}/review", response_model=MemoLinkReviewResult)
def review_card_endpoint(
    *,
    db: Session = Depends(deps.get_db_session),
    current_user: User = Depends(deps.get_current_user),
    card_id: int,
    review_in: MemoLinkReviewCreate,
) -> MemoLinkReviewResult:
    card = _get_card_owned_by_user(db=db, current_user=current_user, card_id=card_id)

    review_time = review_in.reviewed_at or datetime.utcnow()
    outcome = review_card(db=db, card=card, quality=review_in.quality, review_time=review_time)

    db.commit()
    db.refresh(card)
    db.refresh(outcome.log)

    return MemoLinkReviewResult(
        card=MemoLinkCardInDB.from_orm(card),
        review=MemoLinkReviewLogInDB.from_orm(outcome.log),
    )
