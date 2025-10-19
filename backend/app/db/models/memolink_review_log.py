from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class MemoLinkReviewLog(Base):
    __tablename__ = "memolink_review_logs"

    id = Column(Integer, primary_key=True, index=True)
    card_id = Column(
        Integer,
        ForeignKey("memolink_cards.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    reviewed_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    quality = Column(Integer, nullable=False)
    interval_before = Column(Integer, nullable=False)
    interval_after = Column(Integer, nullable=False)
    ease_factor_before = Column(Float, nullable=False)
    ease_factor_after = Column(Float, nullable=False)
    repetition_before = Column(Integer, nullable=False)
    repetition_after = Column(Integer, nullable=False)
    lapses_before = Column(Integer, nullable=False)
    lapses_after = Column(Integer, nullable=False)

    card = relationship("MemoLinkCard", back_populates="reviews")
