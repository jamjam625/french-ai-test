from __future__ import annotations

from typing import Any, Mapping, Sequence

from sqlalchemy.orm import Session

from app.db.models.memolink_card import MemoLinkCard
from app.services.srs_service import MemoLinkSeed, create_cards_bulk


def _feedback_priority(item: Mapping[str, Any]) -> float:
    for key in ("score", "priority", "weight"):
        value = item.get(key)
        if isinstance(value, (int, float)):
            return float(value)
    return 0.0


def generate_memolink_cards(
    *,
    db: Session,
    user_id: int,
    feedback_items: Sequence[Mapping[str, Any]],
    limit: int = 5,
) -> list[MemoLinkCard]:
    """Transform rubric feedback entries into MemoLink review cards."""

    if not feedback_items:
        return []

    ranked_items = sorted(feedback_items, key=_feedback_priority, reverse=True)

    seeds: list[MemoLinkSeed] = []
    for entry in ranked_items[:limit]:
        front = (
            str(
                entry.get("front")
                or entry.get("prompt")
                or entry.get("original")
                or entry.get("text")
                or ""
            )
            .strip()
        )
        back = (
            str(
                entry.get("back")
                or entry.get("suggested")
                or entry.get("correction")
                or entry.get("response")
                or ""
            )
            .strip()
        )

        if not front or not back:
            continue

        extra: dict[str, Any] = {
            "source": "rubric",
            "criterion": entry.get("criterion") or entry.get("category"),
            "explanation": entry.get("explanation") or entry.get("feedback"),
        }
        lesson_id = entry.get("lesson_id")
        if lesson_id is not None:
            extra["lesson_id"] = lesson_id

        seeds.append(MemoLinkSeed(prompt=front, response=back, extra=extra))

    if not seeds:
        return []

    return create_cards_bulk(db=db, user_id=user_id, seeds=seeds)


__all__ = ["generate_memolink_cards"]
