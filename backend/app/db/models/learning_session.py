from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Interval, String, Text
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class LearningSession(Base):
    __tablename__ = "learning_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    topic = Column(String(255), nullable=False)
    notes = Column(Text, nullable=True)
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    duration = Column(Interval, nullable=True)

    user = relationship("User", back_populates="sessions")

    @property
    def duration_minutes(self) -> Optional[int]:
        if self.duration is None:
            return None
        return int(self.duration.total_seconds() // 60)
