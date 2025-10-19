from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import IntEnum

from app.db.models.memolink_card import MemoLinkCard

SM2_DEFAULT_EASE = 2.5
SM2_MIN_EASE = 1.3


class ReviewQuality(IntEnum):
    """Enumerated quality responses compatible with the SM-2 algorithm."""

    COMPLETE_BLACKOUT = 0
    INCORRECT = 1
    INCORRECT_HESITATION = 2
    CORRECT_DIFFICULT = 3
    CORRECT_DOUBTFUL = 4
    PERFECT = 5


@dataclass(slots=True)
class SchedulingResult:
    """Result of scheduling a review for a MemoLink card."""

    card: MemoLinkCard
    quality: int
    review_time: datetime
    previous_interval: int
    previous_repetition: int
    previous_ease_factor: float
    previous_lapses: int


def _clamp_quality(quality: int) -> int:
    if quality < 0:
        return 0
    if quality > 5:
        return 5
    return quality


def schedule_sm2_review(
    card: MemoLinkCard,
    *,
    quality: int,
    review_time: datetime | None = None,
) -> SchedulingResult:
    """Apply the SM-2 scheduling algorithm to the provided card.

    Args:
        card: The :class:`MemoLinkCard` being reviewed.
        quality: Integer quality score provided by the learner (0-5 inclusive).
        review_time: Optional override for the time of review. Defaults to ``datetime.utcnow``.

    Returns:
        SchedulingResult capturing the prior state of the card. The ``card`` instance is
        mutated in-place with the updated scheduling data.
    """

    if review_time is None:
        review_time = datetime.utcnow()

    quality = _clamp_quality(int(quality))

    previous_interval = card.interval
    previous_repetition = card.repetition
    previous_ease_factor = card.ease_factor
    previous_lapses = card.lapses

    if quality < 3:
        # Failure: reset repetition count and schedule a short interval retry.
        card.repetition = 0
        card.interval = 1
        card.lapses = card.lapses + 1
    else:
        if card.repetition == 0:
            card.interval = 1
        elif card.repetition == 1:
            card.interval = 6
        else:
            card.interval = max(1, round(card.interval * card.ease_factor))
        card.repetition = card.repetition + 1

    ease_delta = 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
    card.ease_factor = max(SM2_MIN_EASE, card.ease_factor + ease_delta)

    card.last_reviewed_at = review_time
    card.due = review_time + timedelta(days=card.interval)

    scheduling_result = SchedulingResult(
        card=card,
        quality=quality,
        review_time=review_time,
        previous_interval=previous_interval,
        previous_repetition=previous_repetition,
        previous_ease_factor=previous_ease_factor,
        previous_lapses=previous_lapses,
    )

    return scheduling_result
