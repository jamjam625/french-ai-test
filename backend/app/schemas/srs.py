from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field, validator


class MemoLinkCardBase(BaseModel):
    prompt: str = Field(..., min_length=1)
    response: str = Field(..., min_length=1)
    suspended: bool = False
    extra: Dict[str, Any] = Field(default_factory=dict)


class MemoLinkCardCreate(MemoLinkCardBase):
    pass


class MemoLinkCardUpdate(BaseModel):
    prompt: Optional[str] = Field(None, min_length=1)
    response: Optional[str] = Field(None, min_length=1)
    suspended: Optional[bool] = None
    extra: Optional[Dict[str, Any]] = None


class MemoLinkCardInDB(MemoLinkCardBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    due: datetime
    interval: int
    repetition: int
    ease_factor: float
    lapses: int
    last_reviewed_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class MemoLinkReviewCreate(BaseModel):
    quality: int = Field(..., ge=0, le=5)
    reviewed_at: Optional[datetime] = None

    @validator("quality")
    def _quality_range(cls, value: int) -> int:
        if value < 0 or value > 5:
            raise ValueError("quality must be between 0 and 5 inclusive")
        return value


class MemoLinkReviewLogInDB(BaseModel):
    id: int
    card_id: int
    reviewed_at: datetime
    quality: int
    interval_before: int
    interval_after: int
    ease_factor_before: float
    ease_factor_after: float
    repetition_before: int
    repetition_after: int
    lapses_before: int
    lapses_after: int

    class Config:
        orm_mode = True


class MemoLinkReviewResult(BaseModel):
    card: MemoLinkCardInDB
    review: MemoLinkReviewLogInDB


class MemoLinkRubricItem(BaseModel):
    front: str = Field(..., min_length=1)
    back: str = Field(..., min_length=1)
    extra: Dict[str, Any] | None = None


class MemoLinkFromRubricRequest(BaseModel):
    lesson_id: Optional[int] = None
    items: list[MemoLinkRubricItem]
    auto_srs: bool = True

    @validator("items")
    def _ensure_items_present(cls, value: list[MemoLinkRubricItem]) -> list[MemoLinkRubricItem]:
        if not value:
            raise ValueError("at least one MemoLink item is required")
        return value


class MemoLinkCardSummary(BaseModel):
    id: int
    prompt: str
    response: str
    extra: Dict[str, Any] | None = None
    next_review: datetime

    class Config:
        orm_mode = True

