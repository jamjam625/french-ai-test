from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import Session

from app.db.models.memolink_card import MemoLinkCard
from app.db.models.memolink_review_log import MemoLinkReviewLog
from app.srs.scheduler import SchedulingResult, schedule_sm2_review


@dataclass(slots=True)
class ReviewOutcome:
    """Container for a card review update and corresponding log entry."""

    card: MemoLinkCard
    log: MemoLinkReviewLog
    scheduling: SchedulingResult


def review_card(
    *,
    db: Session,
    card: MemoLinkCard,
    quality: int,
    review_time: datetime | None = None,
) -> ReviewOutcome:
    """Record a review for a MemoLink card using the SM-2 scheduler."""

    scheduling = schedule_sm2_review(card, quality=quality, review_time=review_time)

    log = MemoLinkReviewLog(
        card_id=card.id,
        reviewed_at=scheduling.review_time,
        quality=scheduling.quality,
        interval_before=scheduling.previous_interval,
        interval_after=card.interval,
        ease_factor_before=scheduling.previous_ease_factor,
        ease_factor_after=card.ease_factor,
        repetition_before=scheduling.previous_repetition,
        repetition_after=card.repetition,
        lapses_before=scheduling.previous_lapses,
        lapses_after=card.lapses,
    )

    db.add(log)
    # The card is already tracked by the session; flushing persists both card and log.
    db.flush()

    return ReviewOutcome(card=card, log=log, scheduling=scheduling)
