"""Utilities for enriching rubric feedback with empathetic tone."""

from __future__ import annotations

import os
from typing import Dict

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

_OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
_client: OpenAI | None = OpenAI(api_key=_OPENAI_API_KEY) if _OPENAI_API_KEY else None

EMPATHY_SYSTEM_PROMPT = (
    "You are EmpathyGPT™, an encouraging tutor who rewrites feedback in a warm, "
    "motivating tone while keeping corrections clear."
)


def get_openai_client() -> OpenAI:
    """Return a configured OpenAI client or raise if credentials are missing."""

    if _client is None:
        raise RuntimeError("OpenAI API key is not configured.")
    return _client


def process_feedback_with_empathy(feedback_text: str, user_id: int) -> Dict[str, str]:
    """Rewrite feedback using EmpathyGPT while preserving the raw message."""

    # The user_id is accepted to allow future personalization (e.g. tone tuning).
    del user_id

    client = get_openai_client()
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": EMPATHY_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "Please rewrite the following rubric feedback so that it stays "
                    "helpful but sounds encouraging and motivating.\n\n" + feedback_text
                ),
            },
        ],
        temperature=0.7,
    )

    if not completion.choices:
        raise RuntimeError("EmpathyGPT returned no choices.")

    empathy_text = (completion.choices[0].message.content or "").strip()
    if not empathy_text:
        raise RuntimeError("EmpathyGPT returned empty feedback.")

    return {"empathy_text": empathy_text, "raw_feedback": feedback_text}


__all__ = ["process_feedback_with_empathy", "get_openai_client"]
