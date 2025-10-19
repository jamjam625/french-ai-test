from datetime import timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api import deps
from app.db.models.learning_session import LearningSession
from app.db.models.user import User
from app.schemas.user import LearningSessionCreate, LearningSessionInDB, LearningSessionSummary

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("/", response_model=LearningSessionInDB, status_code=201)
def create_session(
    *,
    db: Session = Depends(deps.get_db_session),
    current_user: User = Depends(deps.get_current_user),
    session_in: LearningSessionCreate,
) -> LearningSession:
    duration = None
    if session_in.duration_minutes is not None:
        duration = timedelta(minutes=session_in.duration_minutes)

    session = LearningSession(
        user_id=current_user.id,
        topic=session_in.topic,
        notes=session_in.notes,
        started_at=session_in.started_at,
        duration=duration,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/me", response_model=list[LearningSessionInDB])
def list_my_sessions(
    *,
    db: Session = Depends(deps.get_db_session),
    current_user: User = Depends(deps.get_current_user),
) -> list[LearningSession]:
    sessions = (
        db.query(LearningSession)
        .filter(LearningSession.user_id == current_user.id)
        .order_by(LearningSession.started_at.desc())
        .all()
    )
    return sessions


@router.get("/summary", response_model=LearningSessionSummary)
def sessions_summary(
    *,
    db: Session = Depends(deps.get_db_session),
    current_user: User = Depends(deps.get_current_user),
) -> LearningSessionSummary:
    sessions = (
        db.query(LearningSession)
        .filter(LearningSession.user_id == current_user.id)
        .all()
    )

    if not sessions:
        return LearningSessionSummary(total_sessions=0, total_duration_minutes=0)

    total_sessions = len(sessions)
    total_duration_minutes = 0
    for session in sessions:
        if session.duration:
            total_duration_minutes += int(session.duration.total_seconds() // 60)

    return LearningSessionSummary(
        total_sessions=total_sessions, total_duration_minutes=total_duration_minutes
    )
