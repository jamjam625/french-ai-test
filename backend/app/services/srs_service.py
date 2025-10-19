from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Dict, Sequence

from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.db.models.memolink_card import MemoLinkCard


@dataclass(slots=True)
class MemoLinkSeed:
    prompt: str
    response: str
    extra: Dict[str, Any] | None = None
    suspended: bool = False


def _coerce_seed(item: MemoLinkSeed | Dict[str, Any]) -> MemoLinkSeed:
    if isinstance(item, MemoLinkSeed):
        return item
    prompt = str(item.get("prompt") or item.get("front") or "").strip()
    response = str(item.get("response") or item.get("back") or "").strip()
    extra = item.get("extra") or {}
    suspended = bool(item.get("suspended", False))
    return MemoLinkSeed(prompt=prompt, response=response, extra=extra, suspended=suspended)


def create_cards_bulk(
    *,
    db: Session,
    user_id: int,
    seeds: Sequence[MemoLinkSeed | Dict[str, Any]],
    dedupe_window_days: int = 30,
) -> list[MemoLinkCard]:
    """Persist a batch of MemoLink cards while preventing recent duplicates."""

    if not seeds:
        return []

    normalized: dict[tuple[str, str], MemoLinkSeed] = {}
    ordered_keys: list[tuple[str, str]] = []
    for raw in seeds:
        seed = _coerce_seed(raw)
        prompt = seed.prompt.strip()
        response = seed.response.strip()
        if not prompt or not response:
            continue
        key = (prompt, response)
        if key in normalized:
            continue
        normalized[key] = MemoLinkSeed(
            prompt=prompt,
            response=response,
            extra=seed.extra or {},
            suspended=seed.suspended,
        )
        ordered_keys.append(key)

    if not ordered_keys:
        return []

    cutoff = datetime.utcnow() - timedelta(days=dedupe_window_days)

    filters = [
        and_(MemoLinkCard.prompt == prompt, MemoLinkCard.response == response)
        for prompt, response in ordered_keys
    ]

    recent_pairs: set[tuple[str, str]] = set()
    if filters:
        existing = (
            db.query(MemoLinkCard.prompt, MemoLinkCard.response)
            .filter(MemoLinkCard.user_id == user_id)
            .filter(MemoLinkCard.created_at >= cutoff)
            .filter(or_(*filters))
            .all()
        )
        recent_pairs = {(prompt, response) for prompt, response in existing}

    new_cards: list[MemoLinkCard] = []
    for key in ordered_keys:
        if key in recent_pairs:
            continue
        seed = normalized[key]
        card = MemoLinkCard(
            user_id=user_id,
            prompt=seed.prompt,
            response=seed.response,
            extra=seed.extra or {},
            suspended=seed.suspended,
        )
        new_cards.append(card)

    if not new_cards:
        return []

    db.add_all(new_cards)
    db.flush()

    return new_cards


__all__ = ["MemoLinkSeed", "create_cards_bulk"]
