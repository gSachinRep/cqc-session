from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class CourseCreate(BaseModel):
    title: str
    description: str = ""
    tags: list[str] = Field(default_factory=list)


class CourseRead(CourseCreate):
    id: int


class AuthRegister(BaseModel):
    email: str
    password: str
    role: str = "learner"


class AuthLogin(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    role: str


class LessonCreate(BaseModel):
    course_id: int
    title: str
    kind: str = "interactive"
    content_html: str
    estimated_minutes: int = 10


class LessonRead(LessonCreate):
    id: int


class AnalyticsEventCreate(BaseModel):
    course_id: int
    lesson_id: int
    event_type: str
    payload: dict[str, Any] = Field(default_factory=dict)


class QuizAttemptCreate(BaseModel):
    quiz_id: int
    answers: dict[str, Any] = Field(default_factory=dict)


class TutorRequest(BaseModel):
    course_id: int
    lesson_id: int
    prompt: str


class SandboxRunRequest(BaseModel):
    language: str
    code: str
    stdin: str = ""


class SubmissionCreate(BaseModel):
    assignment_id: str
    payload: dict[str, Any]


class ProctorEventCreate(BaseModel):
    assessment_id: str
    severity: str
    event_type: str
    payload: dict[str, Any] = Field(default_factory=dict)


class JobRead(BaseModel):
    id: int
    user_id: int
    job_type: str
    status: str
    payload: dict[str, Any]
    result: dict[str, Any]
    error: str


class Timestamped(BaseModel):
    timestamp: datetime


class ComicBubble(BaseModel):
    heading: str
    narration: str
    prompt: str
    tip: str


class ComicChapter(BaseModel):
    id: int
    title: str
    subtitle: str
    summary: str
    tags: list[str] = Field(default_factory=list)
    duration: str
    audio: bool = False
    cover: str
    bubbles: list[ComicBubble] = Field(default_factory=list)


class SampleComicCourse(BaseModel):
    title: str
    chapters: list[ComicChapter] = Field(default_factory=list)
