from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import Any, Callable

from sqlalchemy.orm import Session

from app.core.config import settings
from app.db import SessionLocal
from app.models import TaskJob

Runner = Callable[[dict[str, Any]], dict[str, Any]]


class JobQueueService:
    def __init__(self, workers: int = 4):
        self.executor = ThreadPoolExecutor(max_workers=workers)

    def enqueue(self, db: Session, user_id: int, job_type: str, payload: dict[str, Any], runner: Runner) -> TaskJob:
        job = TaskJob(user_id=user_id, job_type=job_type, status="pending", payload=payload)
        db.add(job)
        db.commit()
        db.refresh(job)

        self.executor.submit(self._run_job, job.id, payload, runner)
        return job

    def _run_job(self, job_id: int, payload: dict[str, Any], runner: Runner) -> None:
        db = SessionLocal()
        try:
            job = db.query(TaskJob).filter(TaskJob.id == job_id).first()
            if not job:
                return
            job.status = "running"
            job.started_at = datetime.utcnow()
            db.commit()

            result = runner(payload)

            job.status = "completed"
            job.result = result
            job.finished_at = datetime.utcnow()
            db.commit()
        except Exception as exc:
            job = db.query(TaskJob).filter(TaskJob.id == job_id).first()
            if job:
                job.status = "failed"
                job.error = str(exc)
                job.finished_at = datetime.utcnow()
                db.commit()
        finally:
            db.close()


job_queue = JobQueueService(workers=settings.job_workers)
