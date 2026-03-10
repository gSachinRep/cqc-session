from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user, require_roles
from app.db import get_db
from app.models import ProctorEvent, User
from app.schemas import ProctorEventCreate
from app.services.proctoring import proctoring_service

router = APIRouter(prefix="/proctoring", tags=["proctoring"])


@router.post("/events")
def ingest_proctor_event(
    payload: ProctorEventCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    evaluated = proctoring_service.evaluate_event(payload.event_type, payload.payload)
    row = ProctorEvent(
        user_id=user.id,
        assessment_id=payload.assessment_id,
        severity=evaluated["severity"],
        event_type=payload.event_type,
        payload=payload.payload,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"event": row, "evaluation": evaluated}


@router.get("/events")
def list_proctor_events(db: Session = Depends(get_db), _: User = Depends(require_roles("instructor", "admin"))):
    return db.query(ProctorEvent).order_by(ProctorEvent.id.desc()).limit(200).all()
