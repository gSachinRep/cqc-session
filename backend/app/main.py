from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.config import settings
from app.core.security import hash_password
from app.db import Base, SessionLocal, engine
from app.models import Course, Lesson, Quiz, User
from app.routers import ai, analytics, assessments, auth, courses, jobs, proctoring

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _sqlite_column_exists(table: str, column: str) -> bool:
    with engine.connect() as conn:
        rows = conn.execute(text(f"PRAGMA table_info({table});")).fetchall()
    return any(row[1] == column for row in rows)


def apply_schema_updates() -> None:
    # Lightweight migrations for dev SQLite so upgrades do not require table reset.
    if not _sqlite_column_exists("users", "password_hash"):
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE users ADD COLUMN password_hash VARCHAR(255) DEFAULT '';"))
    if not _sqlite_column_exists("users", "password_salt"):
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE users ADD COLUMN password_salt VARCHAR(64) DEFAULT '';"))


app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(courses.router, prefix=settings.api_prefix)
app.include_router(assessments.router, prefix=settings.api_prefix)
app.include_router(analytics.router, prefix=settings.api_prefix)
app.include_router(ai.router, prefix=settings.api_prefix)
app.include_router(proctoring.router, prefix=settings.api_prefix)
app.include_router(jobs.router, prefix=settings.api_prefix)


apply_schema_updates()


def seed_baseline_data() -> None:
    db = SessionLocal()
    try:
        learner = db.query(User).filter(User.id == 1).first()
        if not learner:
            pwd_hash, pwd_salt = hash_password("demo123")
            db.add(
                User(
                    id=1,
                    email="learner@example.com",
                    role="learner",
                    password_hash=pwd_hash,
                    password_salt=pwd_salt,
                )
            )
        elif not learner.password_hash or not learner.password_salt:
            pwd_hash, pwd_salt = hash_password("demo123")
            learner.password_hash = pwd_hash
            learner.password_salt = pwd_salt

        instructor = db.query(User).filter(User.id == 2).first()
        if not instructor:
            pwd_hash, pwd_salt = hash_password("demo123")
            db.add(
                User(
                    id=2,
                    email="instructor@example.com",
                    role="instructor",
                    password_hash=pwd_hash,
                    password_salt=pwd_salt,
                )
            )
        elif not instructor.password_hash or not instructor.password_salt:
            pwd_hash, pwd_salt = hash_password("demo123")
            instructor.password_hash = pwd_hash
            instructor.password_salt = pwd_salt

        admin = db.query(User).filter(User.id == 3).first()
        if not admin:
            pwd_hash, pwd_salt = hash_password("demo123")
            db.add(
                User(
                    id=3,
                    email="admin@example.com",
                    role="admin",
                    password_hash=pwd_hash,
                    password_salt=pwd_salt,
                )
            )
        elif not admin.password_hash or not admin.password_salt:
            pwd_hash, pwd_salt = hash_password("demo123")
            admin.password_hash = pwd_hash
            admin.password_salt = pwd_salt
        if not db.query(Course).filter(Course.id == 1).first():
            db.add(Course(id=1, title="AI-Native Learning Systems", description="Build adaptive LMS components."))
        if not db.query(Lesson).filter(Lesson.id == 1).first():
            db.add(
                Lesson(
                    id=1,
                    course_id=1,
                    title="Evaluation Pipelines 101",
                    kind="interactive",
                    content_html="<h3>Evaluation Pipelines</h3><p>Combine objective checks and rubric-based AI scoring.</p>",
                    estimated_minutes=12,
                )
            )
        if not db.query(Quiz).filter(Quiz.id == 1).first():
            db.add(Quiz(id=1, lesson_id=1, title="Checkpoint Quiz", quiz_meta={"adaptive": True}))
        db.commit()
    finally:
        db.close()


seed_baseline_data()


@app.get("/health")
def health():
    return {"status": "ok"}
