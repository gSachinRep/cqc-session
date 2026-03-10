from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db import get_db
from app.models import User
from app.schemas import SandboxRunRequest, TutorRequest
from app.services.job_queue import job_queue
from app.services.rag import rag_service
from app.services.sandbox import sandbox_service

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/tutor")
def contextual_tutor(payload: TutorRequest, user: User = Depends(get_current_user)):
    context = rag_service.retrieve_context(payload.course_id, payload.lesson_id, payload.prompt)
    external_sources = context.get("external_sources", [])
    external_matches = sum(len(source.get("documents", [])) for source in external_sources)
    answer = (
        "Based on this lesson, focus on one concept at a time, compare alternatives, "
        "and validate your understanding with a checkpoint question. "
        f"Live regulatory matches found: {external_matches}."
    )
    citations = [
        {"source": "lesson_context", "match": snippet}
        for snippet in context.get("snippets", [])
    ]
    for source in external_sources:
        source_name = str(source.get("source", "regulatory_source"))
        for item in source.get("documents", []):
            citations.append(
                {
                    "source": source_name,
                    "match": item.get("snippet", ""),
                    "url": item.get("url", ""),
                }
            )
    return {"answer": answer, "context": context, "citations": citations, "requested_by": user.id}


@router.post("/sandbox/run")
def run_code(payload: SandboxRunRequest, user: User = Depends(get_current_user)):
    return sandbox_service.run(
        language=payload.language,
        code=payload.code,
        stdin=payload.stdin,
    )


@router.post("/sandbox/jobs")
def enqueue_sandbox_run(
    payload: SandboxRunRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    job = job_queue.enqueue(
        db=db,
        user_id=user.id,
        job_type="sandbox_run",
        payload=payload.model_dump(),
        runner=lambda item: sandbox_service.run(
            language=str(item["language"]),
            code=str(item["code"]),
            stdin=str(item.get("stdin", "")),
        ),
    )
    return {
        "job_id": job.id,
        "status": job.status,
        "job_type": job.job_type,
    }
