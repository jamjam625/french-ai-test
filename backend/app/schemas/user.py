from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    bio: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None


class UserInDBBase(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class User(UserInDBBase):
    pass


class UserInDB(UserInDBBase):
    hashed_password: str


class LearningSessionBase(BaseModel):
    topic: str
    notes: Optional[str] = None
    duration_minutes: Optional[int] = None
    started_at: Optional[datetime] = None


class LearningSessionCreate(LearningSessionBase):
    topic: str


class LearningSessionInDB(LearningSessionBase):
    id: int
    user_id: int
    started_at: datetime

    class Config:
        orm_mode = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: Optional[str] = None
    exp: Optional[int] = None


class LearningSessionSummary(BaseModel):
    total_sessions: int
    total_duration_minutes: int
