import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import get_current_user, require_roles
from app.db import get_db
from app.models import Course, Lesson, User
from app.schemas import CourseCreate, LessonCreate, SampleComicCourse

router = APIRouter(prefix="/courses", tags=["courses"])
CONTENT_ROOT = Path(__file__).resolve().parents[1] / "content"


def _sample_course_path() -> Path:
    return CONTENT_ROOT / "sample_comic_course.json"


@router.post("")
def create_course(
    payload: CourseCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("instructor", "admin")),
):
    course = Course(title=payload.title, description=payload.description, tags=payload.tags)
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


@router.get("")
def list_courses(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Course).all()


@router.get("/{course_id}")
def get_course(course_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    lessons = db.query(Lesson).filter(Lesson.course_id == course_id).all()
    return {"course": course, "lessons": lessons}


@router.post("/lessons")
def create_lesson(
    payload: LessonCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("instructor", "admin")),
):
    lesson = Lesson(**payload.model_dump())
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    return lesson


@router.get("/{course_id}/lessons")
def list_lessons(course_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Lesson).filter(Lesson.course_id == course_id).all()


@router.get("/sample/comic-course")
def get_sample_comic_course():
    content_path = _sample_course_path()
    if not content_path.exists():
        raise HTTPException(status_code=404, detail="Sample comic course content is not configured")
    try:
        return json.loads(content_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=500, detail=f"Invalid sample comic course JSON: {exc.msg}") from exc


@router.put("/sample/comic-course")
def update_sample_comic_course(payload: SampleComicCourse):
    content_path = _sample_course_path()
    content_path.parent.mkdir(parents=True, exist_ok=True)
    content_path.write_text(
        json.dumps(payload.model_dump(), ensure_ascii=True, indent=2) + "\n",
        encoding="utf-8",
    )
    return {"status": "saved", "chapters": len(payload.chapters)}
