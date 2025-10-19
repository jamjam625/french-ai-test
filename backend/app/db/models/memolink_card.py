from datetime import datetime
from typing import List

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, Text
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class MemoLinkCard(Base):
    __tablename__ = "memolink_cards"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    prompt = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )
    due = Column(DateTime, default=datetime.utcnow, nullable=False)
    interval = Column(Integer, default=1, nullable=False)
    repetition = Column(Integer, default=0, nullable=False)
    ease_factor = Column(Float, default=2.5, nullable=False)
    lapses = Column(Integer, default=0, nullable=False)
    last_reviewed_at = Column(DateTime, nullable=True)
    suspended = Column(Boolean, default=False, nullable=False)
    extra = Column(JSON, default=dict, nullable=False)

    user = relationship("User", back_populates="cards")
    reviews: List["MemoLinkReviewLog"] = relationship(
        "MemoLinkReviewLog",
        back_populates="card",
        cascade="all, delete-orphan",
        order_by="MemoLinkReviewLog.reviewed_at.desc()",
    )
