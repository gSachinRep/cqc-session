from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db import get_db
from app.models import AnalyticsEvent, User
from app.schemas import AnalyticsEventCreate
from app.services.recommender import recommender

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.post("/events")
def track_event(payload: AnalyticsEventCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    event = AnalyticsEvent(user_id=user.id, **payload.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return {"status": "ok", "event_id": event.id}


@router.get("/dashboard/{user_id}")
def learner_dashboard(user_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    target_user_id = user_id if user.role == "admin" else user.id
    since = datetime.utcnow() - timedelta(days=7)
    events = db.query(AnalyticsEvent).filter(AnalyticsEvent.user_id == target_user_id, AnalyticsEvent.ts >= since).all()

    time_on_task = sum(float(e.payload.get("seconds", 0)) for e in events if e.event_type == "time_on_task") / 60
    checkpoints = [e for e in events if e.event_type == "checkpoint"]
    engagement = min(len(events) / 100.0, 1.0)
    latest_score = checkpoints[-1].payload.get("score", 0.5) if checkpoints else 0.5

    path = recommender.recommend(float(latest_score), float(time_on_task), float(engagement))
    return {
        "weekly_summary": {
            "events": len(events),
            "time_on_task_minutes": round(time_on_task, 2),
            "engagement": round(engagement, 3),
        },
        "adaptive_path": path,
    }
