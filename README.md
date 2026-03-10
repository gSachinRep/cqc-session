# NextGen LMS Platform (MVP Foundation)

This project is a working LMS baseline that implements core pathways for:

- Native HTML5/JS interactive lesson player with granular click/checkpoint analytics events.
- Docker-isolated sandbox execution for Python/JS/SQL with strict runtime limits and fallback behavior.
- Quiz attempts and adaptive recommendation hooks.
- AI tutor endpoint with retrieval-style context and cited snippets.
- Submission scoring pipeline with multi-dimensional rubric output.
- Plagiarism scoring hook.
- Proctoring event ingestion/evaluation (tab switch, face detection, identity mismatch).
- Learner dashboard aggregate endpoint (engagement, time-on-task, adaptive next-step recommendation).
- JWT authentication + RBAC-protected routes.
- Async job queue for long-running sandbox and grading tasks.

## Repository layout

- `/Users/saching/Documents/New project/backend`: FastAPI backend + SQLAlchemy models
- `/Users/saching/Documents/New project/frontend`: Vite + React responsive web client
- `/Users/saching/Documents/New project/docker-compose.yml`: Local multi-service startup

## Implemented modules mapped to your feature set

1. Content player + event tracking:
- Inline lesson renderer and event APIs (`interaction_click`, `checkpoint`, `time_on_task`).

2. Assessment + grading:
- Quiz attempt submission + autograding.
- Assignment submission scoring with weighted rubric dimensions.

3. AI + RAG:
- Tutor endpoint that retrieves contextual snippets and returns grounded responses with citations.

4. Proctoring:
- Event intake and severity classifier for browser and identity signals.

5. Adaptive learning path:
- Recommendation engine based on score, time-on-task, and engagement.

6. Extensible architecture for advanced features:
- Service-layer modules ready to extend:
  - containerized sandbox execution,
  - AST/MOSS plagiarism,
  - notebook/data-science autograding,
  - campaign/SEO evaluators,
  - API/devops graders,
  - debate simulation scoring,
  - dashboard design evaluator,
  - AI-agent eval harness.

## Run locally

### Option A: Docker Compose

```bash
docker compose up
```

- API: [http://localhost:8000/docs](http://localhost:8000/docs)
- Web app: [http://localhost:5500](http://localhost:5500)

### Option B: Manual

```bash
cd /Users/saching/Documents/New\ project/backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

In another terminal:

```bash
cd /Users/saching/Documents/New\ project/frontend
npm install
npm run dev
```

## Key API endpoints

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `POST /api/v1/courses`
- `POST /api/v1/courses/lessons`
- `POST /api/v1/analytics/events`
- `GET /api/v1/analytics/dashboard/{user_id}`
- `POST /api/v1/assessments/quiz-attempts`
- `POST /api/v1/assessments/submissions`
- `POST /api/v1/assessments/submissions/async`
- `POST /api/v1/ai/tutor`
- `POST /api/v1/ai/sandbox/run`
- `POST /api/v1/ai/sandbox/jobs`
- `GET /api/v1/jobs/{job_id}`
- `POST /api/v1/proctoring/events`
- `GET /api/v1/proctoring/events`

## Demo accounts

All seeded with password `demo123`:

- `learner@example.com`
- `instructor@example.com`
- `admin@example.com`

## What to build next for full production parity

1. Add organization/tenant-aware RBAC and scoped course permissions.
2. Move in-process queue to distributed workers (Redis/Celery/RQ).
3. Integrate vector DB for real RAG grounding over course assets.
4. Add WebRTC/video ingestion service for real proctoring with escalation workflow.
5. Add versioned rubrics, retry policies, and human-in-loop override UX.
6. Add CI/CD and automated test suites.
