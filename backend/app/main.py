from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, cards, sessions, users
from app.routers import memolink, rubric
from app.core.config import get_settings
from app.db import base  # noqa: F401
from app.db.base import Base
from app.db.session import engine

settings = get_settings()

app = FastAPI(title=settings.project_name)

if settings.backend_cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.backend_cors_origins],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(users.router, prefix=settings.api_v1_prefix)
app.include_router(sessions.router, prefix=settings.api_v1_prefix)
app.include_router(cards.router, prefix=settings.api_v1_prefix)
app.include_router(memolink.router, prefix=settings.api_v1_prefix)
app.include_router(rubric.router, prefix=settings.api_v1_prefix)
