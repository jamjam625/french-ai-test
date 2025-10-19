from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api import deps
from app.db.models.user import User
from app.schemas.srs import MemoLinkCardSummary, MemoLinkFromRubricRequest
from app.services.srs_service import MemoLinkSeed, create_cards_bulk

router = APIRouter(prefix="/memolink", tags=["memolink"])


@router.post(
    "/from_rubric",
    response_model=list[MemoLinkCardSummary],
    status_code=status.HTTP_201_CREATED,
)
def create_memolink_from_rubric(
    *,
    payload: MemoLinkFromRubricRequest,
    db: Session = Depends(deps.get_db_session),
    current_user: User = Depends(deps.get_current_user),
) -> list[MemoLinkCardSummary]:
    extra_lesson = payload.lesson_id

    seeds: list[MemoLinkSeed] = []
    for item in payload.items:
        extra = dict(item.extra or {})
        if extra_lesson is not None and "lesson_id" not in extra:
            extra["lesson_id"] = extra_lesson
        extra.setdefault("source", "rubric")

        seeds.append(
            MemoLinkSeed(
                prompt=item.front.strip(),
                response=item.back.strip(),
                extra=extra,
                suspended=not payload.auto_srs,
            )
        )

    created_cards = create_cards_bulk(db=db, user_id=current_user.id, seeds=seeds)

    if created_cards:
        db.commit()
        for card in created_cards:
            db.refresh(card)

    return [
        MemoLinkCardSummary(
            id=card.id,
            prompt=card.prompt,
            response=card.response,
            extra=card.extra,
            next_review=card.due,
        )
        for card in created_cards
    ]
