# Implementation Tasks: PDF Question-Answering App — V1

Source plan: [tasks/plan.md](plan.md)
Source spec: [spec/SPEC-pdf-question-answering.md](../spec/SPEC-pdf-question-answering.md)

## Phase 1: Foundations

### Task 1: Establish backend configuration and health endpoint

**Description:** Create the FastAPI backend foundation, environment-based settings, health route, dependency and quality-tool configuration, and a health test.

**Acceptance criteria:**
- [x] `GET /api/health` returns a stable success response without requiring an OpenAI key.
- [x] Backend configuration reads the API key and configurable model IDs only from environment variables; test/lint/coverage tools are configured for the spec's 80% target.
- [x] Backend dependencies and formatting/lint rules are recorded in the backend project files.

**Verification:**
- [x] `cd backend && pip install -r requirements.txt` (Python 3.12 virtual environment).
- [x] `cd backend && pytest --cov=app --cov-report=term-missing --cov-fail-under=80 && ruff check . && ruff format --check .`
- [x] `cd backend && uvicorn app.main:app --host 127.0.0.1 --port 8000` and request `/api/health` locally.

**Dependencies:** None.

**Files likely touched:**
- `backend/requirements.txt`
- `backend/pyproject.toml`
- `backend/app/config.py`
- `backend/app/main.py`
- `backend/tests/test_health.py`

**Estimated scope:** Medium (5 files).

### Task 2: Establish frontend tooling and scripts

**Description:** Create the React/TypeScript/Vite package foundation, lock dependencies, and configure Vite, TypeScript, Vitest, coverage, and lint scripts.

**Acceptance criteria:**
- [x] Frontend dependencies install reproducibly from the committed lockfile.
- [x] Package scripts exist for dev, build, test, and lint; Vitest is configured with the V8 coverage provider and the 80% target.
- [x] Frontend uses the specified React and Vite stack without embedding backend secrets.

**Verification:**
- [x] `cd frontend && npm ci`
- [x] `cd frontend && npm run`

**Dependencies:** None; can be done in parallel with Task 1 if file ownership stays separate.

**Files likely touched:**
- `frontend/package.json`
- `frontend/package-lock.json`
- `frontend/vite.config.ts`
- `frontend/tsconfig.json`

**Estimated scope:** Small (4 files).

### Task 3: Add accessible frontend shell and smoke test

**Description:** Add the Vite entry point and minimal React app shell, plus test setup and a smoke test so the frontend is buildable before feature work.

**Acceptance criteria:**
- [ ] Vite serves an accessible app shell with a clear title and initial upload guidance.
- [ ] A component test verifies the shell renders and frontend test setup works.
- [ ] The frontend can be built and linted from its directory.

**Verification:**
- [ ] `cd frontend && npm run test -- --run --coverage`
- [ ] `cd frontend && npm run lint && npm run build`

**Dependencies:** Task 2.

**Files likely touched:**
- `frontend/index.html`
- `frontend/src/main.tsx`
- `frontend/src/App.tsx`
- `frontend/src/App.test.tsx`
- `frontend/src/test/setup.ts`

**Estimated scope:** Medium (5 files).

### Checkpoint: Foundations
- [ ] Backend health test, frontend tests, lint, and frontend production build pass.
- [ ] Backend starts locally and returns health; the frontend shell loads successfully.
- [ ] Review the app scaffold and proposed HTTP API contract before continuing.

## Phase 2: PDF Upload Slice

### Task 4: Build PDF extraction and session-store core

**Description:** Implement in-memory session data, PDF validation/extraction, and page-aware text chunking. The session store owns idle timestamps, explicit removal, and an expiry operation; HTTP routes and background cleanup are added in Task 5.

**Acceptance criteria:**
- [ ] Valid text PDFs within 25 MiB/200 pages produce page-aware extracted text and bounded overlapping chunks; invalid, encrypted, unreadable, and textless PDFs are rejected.
- [ ] Session data stays in memory; the store supports explicit removal and 30-minute expiry, and its typed model can hold chunks, embeddings, and bounded conversation turns.
- [ ] Session metadata and validation request/response models live under `backend/app/schemas/`.

**Verification:**
- [ ] `cd backend && pytest --cov=app --cov-report=term-missing`
- [ ] `cd backend && ruff check . && ruff format --check .`
- [ ] Unit tests use generated/temporary PDF fixtures and a controllable clock; assert expiry and parsing without writing document data to disk.

**Dependencies:** Task 1.

**Files likely touched:**
- `backend/app/services/pdf.py`
- `backend/app/services/session_store.py`
- `backend/app/schemas/session.py`
- `backend/tests/test_pdf.py`
- `backend/tests/test_session_store.py`

**Estimated scope:** Medium (5 files).

### Task 5: Expose the session lifecycle API

**Description:** Add FastAPI routes for PDF upload and session deletion, connect the in-memory store, and run periodic idle-session cleanup in the application lifespan.

**Acceptance criteria:**
- [ ] `POST /api/sessions` accepts multipart `file` and returns `session_id`, `filename`, and `page_count`; validation failures return actionable HTTP errors.
- [ ] `DELETE /api/sessions/{session_id}` removes session data, and a lifespan-managed sweeper expires idle sessions without requiring a follow-up request.
- [ ] Health/session API tests confirm status codes and response schemas; no document text, prompts, or secrets are logged or persisted.

**Verification:**
- [ ] `cd backend && pytest --cov=app --cov-report=term-missing`
- [ ] `cd backend && ruff check . && ruff format --check .`
- [ ] API tests cover valid upload, invalid input, delete, missing session, and cleanup lifecycle with provider calls absent.

**Dependencies:** Tasks 1 and 4.

**Files likely touched:**
- `backend/app/api/sessions.py`
- `backend/app/main.py`
- `backend/tests/test_sessions_api.py`

**Estimated scope:** Small (3 files).

### Task 6: Connect upload UI and provider disclosure

**Description:** Implement the typed frontend upload client and upload UI, connecting the shell to the session API and showing provider disclosure, upload/processing progress, success, and validation/API errors.

**Acceptance criteria:**
- [ ] A user can select a PDF and see upload progress/state, then see the active filename and page count after success.
- [ ] The UI discloses before upload that extracted text and questions are sent to OpenAI; invalid extension/size and API errors have clear messages.
- [ ] Upload behavior is covered by component/API-client tests with backend calls mocked.

**Verification:**
- [ ] `cd frontend && npm run test -- --run --coverage`
- [ ] `cd frontend && npm run lint && npm run build`
- [ ] Manual local check uploads a valid text PDF and displays a controlled error for a non-PDF.

**Dependencies:** Tasks 3 and 5.

**Files likely touched:**
- `frontend/src/api/client.ts`
- `frontend/src/components/UploadPanel.tsx`
- `frontend/src/components/UploadPanel.test.tsx`
- `frontend/src/App.tsx`
- `frontend/src/App.test.tsx`

**Estimated scope:** Medium (5 files).

### Checkpoint: Upload Slice
- [ ] Valid upload creates a temporary session and displays the expected metadata.
- [ ] Invalid file categories produce actionable errors without retaining data.
- [ ] Explicit deletion and idle expiry are tested; the upload UI and backend remain independently testable.

## Phase 3: Question and Answer Slice

### Task 7: Implement grounded Q&A API and citations

**Description:** Add page-aware embedding/retrieval, OpenAI answer generation, short conversation context, citation mapping, and a question endpoint. Treat document content as untrusted input, constrain answers to retrieved evidence, validate citations, and abstain when evidence is insufficient. Mock provider calls in automated tests.

**Acceptance criteria:**
- [ ] `POST /api/sessions/{session_id}/questions` retrieves relevant chunks and returns an answer with source page/excerpt citations.
- [ ] Unsupported or weakly supported questions return a clear insufficient-evidence response with no fabricated citation.
- [ ] Provider errors and malformed/uncited factual model output are handled safely; tests do not require a key or network.

**Verification:**
- [ ] `cd backend && pytest --cov=app --cov-report=term-missing`
- [ ] `cd backend && ruff check . && ruff format --check .`
- [ ] Tests cover chunk retrieval/page mapping, follow-up context, valid citations, abstention, malformed output, and provider failure with a mocked OpenAI client.

**Dependencies:** Task 5.

**Files likely touched:**
- `backend/app/api/questions.py`
- `backend/app/main.py`
- `backend/app/schemas/questions.py`
- `backend/app/services/qa.py`
- `backend/tests/test_qa.py`

**Estimated scope:** Medium (5 files).

### Task 8: Connect chat, citations, and session clearing

**Description:** Add the chat experience and connect question/clear-session actions to the API. Render conversation, answer citations, loading and error states, insufficient-evidence messages, and a clear-session action.

**Acceptance criteria:**
- [ ] A user can submit questions after upload and see answers, page citations/excerpts, and the insufficient-evidence response.
- [ ] Loading, empty, API error, and clear-session states are accessible and leave no stale document/chat state in the frontend after clear.
- [ ] Chat, citation display, and clear behavior have frontend tests with API calls mocked.

**Verification:**
- [ ] `cd frontend && npm run test -- --run --coverage`
- [ ] `cd frontend && npm run lint && npm run build`
- [ ] Manual local check asks an answerable and unanswerable question, verifies page citations, then clears the session.

**Dependencies:** Tasks 6 and 7.

**Files likely touched:**
- `frontend/src/api/client.ts`
- `frontend/src/components/ChatPanel.tsx`
- `frontend/src/components/ChatPanel.test.tsx`
- `frontend/src/App.tsx`
- `frontend/src/App.test.tsx`

**Estimated scope:** Medium (5 files).

### Checkpoint: Q&A Slice
- [ ] Mocked tests prove evidence-grounded answers, citation mapping, and abstention without network access.
- [ ] Frontend tests cover answer display, citations, question errors, loading, and clearing.
- [ ] Manual end-to-end Q&A works with a configured API key and local services.

## Phase 4: Finish and Verify

### Task 9: Document setup, privacy, and final acceptance

**Description:** Document local setup, environment configuration, data lifecycle/provider disclosure, supported PDFs, limitations, and the manual acceptance flow; finalize ignore/env example files and run full verification.

**Acceptance criteria:**
- [ ] README setup commands match the approved spec and explain that PDFs are text-based only, session data is in memory, and content/questions are sent to OpenAI.
- [ ] Example environment files contain placeholders only; `.gitignore` excludes local env files, Python environments/caches, and frontend dependencies/build output.
- [ ] All spec success criteria are demonstrated by tests or the manual acceptance check, with both frontend and backend coverage at least 80%.

**Verification:**
- [ ] Backend: `cd backend && pytest --cov=app --cov-report=term-missing --cov-fail-under=80 && ruff check . && ruff format --check .`
- [ ] Frontend: `cd frontend && npm run test -- --run --coverage && npm run lint && npm run build`
- [ ] Follow the README manual flow with a configured OpenAI API key; confirm unsupported files fail, a supported PDF gets cited answers, an unanswerable question abstains, and clearing removes the session.

**Dependencies:** Tasks 1–8.

**Files likely touched:**
- `README.md`
- `.gitignore`
- `backend/.env.example`
- `frontend/.env.example`

**Estimated scope:** Small (4 files).

### Checkpoint: Complete
- [ ] All task acceptance criteria are met and verification commands pass.
- [ ] Upload, Q&A, citations, insufficient-evidence behavior, provider disclosure, deletion, and expiry are covered.
- [ ] Ready for human review; implementation remains gated on approval of this plan.
