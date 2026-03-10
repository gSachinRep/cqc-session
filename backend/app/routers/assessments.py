from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db import get_db
from app.models import QuizAttempt, Submission, User
from app.schemas import QuizAttemptCreate, SubmissionCreate
from app.services.autograder import autograder_service
from app.services.job_queue import job_queue
from app.services.plagiarism import plagiarism_service
from app.services.scoring import scoring_service

router = APIRouter(prefix="/assessments", tags=["assessments"])


@router.post("/quiz-attempts")
def submit_quiz_attempt(payload: QuizAttemptCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    grade = autograder_service.grade_quiz(payload.answers)
    attempt = QuizAttempt(
        user_id=user.id,
        quiz_id=payload.quiz_id,
        answers=payload.answers,
        score=grade["score"],
        feedback=grade["feedback"],
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return {"attempt": attempt, "grade": grade}


@router.post("/submissions")
def submit_assignment(payload: SubmissionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    ai_result = scoring_service.score_submission(payload.payload)
    plagiarism_score = plagiarism_service.score_similarity(str(payload.payload))

    submission = Submission(
        user_id=user.id,
        assignment_id=payload.assignment_id,
        payload=payload.payload,
        ai_score=ai_result["final_score"],
        plagiarism_score=plagiarism_score,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    return {
        "submission": submission,
        "ai_result": ai_result,
        "plagiarism": {
            "similarity_score": plagiarism_score,
            "flagged": plagiarism_score > 0.6,
        },
    }


@router.post("/submissions/async")
def submit_assignment_async(payload: SubmissionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    def runner(item: dict) -> dict:
        ai_result = scoring_service.score_submission(item["payload"])
        plagiarism_score = plagiarism_service.score_similarity(str(item["payload"]))
        return {
            "ai_result": ai_result,
            "plagiarism": {
                "similarity_score": plagiarism_score,
                "flagged": plagiarism_score > 0.6,
            },
        }

    job = job_queue.enqueue(
        db=db,
        user_id=user.id,
        job_type="submission_grade",
        payload=payload.model_dump(),
        runner=runner,
    )
    return {"job_id": job.id, "status": job.status, "job_type": job.job_type}
