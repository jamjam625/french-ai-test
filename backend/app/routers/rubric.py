"""Routes for generating rubric feedback with OpenAI models."""

from __future__ import annotations

import json
import re
from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Any, Iterable
from threading import Lock

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api import deps
from app.db.models.user import User
from app.services.feedback_service import get_openai_client, process_feedback_with_empathy
from app.services.srs_service import MemoLinkSeed, create_cards_bulk


router = APIRouter(tags=["rubric"])

SYSTEM_PROMPT = (
    "You are RubricAI™, an empathetic and structured language feedback assistant. "
    "Evaluate the learner’s writing based on clarity, structure, grammar, and expression. "
    "Give concise, actionable comments. "
    "Respond strictly as JSON with keys 'feedback' (string) and 'items' (array of objects). "
    "Each item must contain 'learner_sentence', 'corrected_sentence', and 'rubric_criterion'. "
    "Limit to the most impactful five corrections."
)

RATE_LIMIT_WINDOW = timedelta(minutes=1)
RATE_LIMIT_MAX_CALLS = 3
_rate_limiter: dict[int, deque[datetime]] = defaultdict(deque)
_rate_limiter_lock = Lock()


class RubricRequest(BaseModel):
    text: str


class RubricResponse(BaseModel):
    feedback: str
    empathy: str
    cards_created: int


def _parse_json_payload(content: str) -> dict[str, Any]:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def _rate_limit_or_raise(user_id: int) -> None:
    now = datetime.utcnow()
    with _rate_limiter_lock:
        bucket = _rate_limiter[user_id]
        while bucket and now - bucket[0] > RATE_LIMIT_WINDOW:
            bucket.popleft()
        if len(bucket) >= RATE_LIMIT_MAX_CALLS:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please try again shortly.",
            )
        bucket.append(now)


def _build_card_seeds(
    items: Iterable[dict[str, Any]],
    *,
    empathy_text: str,
) -> list[MemoLinkSeed]:
    seeds: list[MemoLinkSeed] = []
    for entry in items:
        front = str(entry.get("learner_sentence") or "").strip()
        back = str(entry.get("corrected_sentence") or "").strip()
        if not front or not back:
            continue
        criterion = entry.get("rubric_criterion") or entry.get("criterion")
        extra = {
            "rubric": criterion,
            "empathy": empathy_text,
        }
        seeds.append(MemoLinkSeed(prompt=front, response=back, extra=extra))
    return seeds


@router.post("/rubric/generate", response_model=RubricResponse)
async def generate_rubric_feedback(
    payload: RubricRequest,
    *,
    db: Session = Depends(deps.get_db_session),
    current_user: User = Depends(deps.get_current_user),
) -> RubricResponse:
    """Return GPT-powered feedback for the submitted learner text."""

    _rate_limit_or_raise(current_user.id)

    try:
        client = get_openai_client()
    except RuntimeError as exc:  # pragma: no cover - configuration guard
        raise HTTPException(status_code=503, detail="RubricAI service is not configured.") from exc

    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": payload.text},
            ],
            temperature=0.4,
        )
    except Exception as exc:  # pragma: no cover - OpenAI failures forwarded to client
        raise HTTPException(status_code=502, detail="RubricAI request failed.") from exc

    if not completion.choices:
        raise HTTPException(status_code=502, detail="RubricAI returned empty feedback.")

    message_content = completion.choices[0].message.content or ""
    if not message_content:
        raise HTTPException(status_code=502, detail="RubricAI returned empty feedback.")

    try:
        payload_data = _parse_json_payload(message_content)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=502, detail="RubricAI response was malformed.") from exc

    feedback_text = str(payload_data.get("feedback") or "").strip()
    items_raw = payload_data.get("items") or []
    if isinstance(items_raw, dict):
        items = [items_raw]
    elif isinstance(items_raw, Iterable) and not isinstance(items_raw, (str, bytes)):
        items = list(items_raw)
    else:
        items = []

    if not feedback_text:
        raise HTTPException(status_code=502, detail="RubricAI returned empty feedback.")

    try:
        empathy_payload = process_feedback_with_empathy(feedback_text, current_user.id)
    except RuntimeError as exc:  # pragma: no cover - configuration guard
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - OpenAI failure from empathy rewrite
        raise HTTPException(status_code=502, detail="EmpathyGPT request failed.") from exc

    empathy_text = empathy_payload["empathy_text"].strip()
    if not empathy_text:
        raise HTTPException(status_code=502, detail="EmpathyGPT returned empty feedback.")

    seeds = _build_card_seeds(items, empathy_text=empathy_text)
    created_cards = create_cards_bulk(db=db, user_id=current_user.id, seeds=seeds)

    cards_created = len(created_cards)
    if cards_created:
        db.commit()
        for card in created_cards:
            db.refresh(card)

    return RubricResponse(
        feedback=feedback_text,
        empathy=empathy_text,
        cards_created=cards_created,
    )

