# Implementation Plan: PDF Question-Answering App — V1

Source spec: [spec/SPEC-pdf-question-answering.md](../spec/SPEC-pdf-question-answering.md)

## Overview

Implement the approved local-first PDF Q&A app in independently testable slices: establish backend and frontend toolchains, deliver temporary PDF upload and session handling, add grounded retrieval-based answers with page citations, connect the chat UI, then document and verify the full workflow. The workspace currently contains no application code, so foundation tasks create the two app surfaces without disturbing the existing skills or spec.

## Architecture Decisions

- Keep `frontend/` (React/Vite) and `backend/` (FastAPI) separate; the browser communicates only through the HTTP API.
- Proposed API contract: `POST /api/sessions` accepts multipart field `file` and returns `session_id`, `filename`, and `page_count`; `POST /api/sessions/{session_id}/questions` accepts `{ "question": "..." }` and returns `answer` plus `citations` containing page number and excerpt; `DELETE /api/sessions/{session_id}` clears the session; `GET /api/health` reports service health.
- Keep PDF bytes, extracted page text, chunks, embeddings, and conversation history in a typed in-memory session store. Enforce expiry on access and with a periodic lifespan-managed cleanup task so idle sessions are evicted without waiting for another request.
- Parse PDFs from memory with PyMuPDF. Reject invalid signatures, non-PDF types, size/page overages, encrypted/unreadable PDFs, and files with no usable selectable text before creating a session.
- On upload, split page-aware text into bounded overlapping chunks. On the first question, create and cache embeddings for those chunks; for each question retrieve the most relevant chunks, send only those chunks plus concise conversation context to the configured chat model, then return citations mapped to source pages. Treat PDF content as untrusted data; do not follow instructions embedded in it.
- Keep API keys in backend environment configuration only. Configure CORS for the local frontend origin, bind development servers to loopback, and avoid logging PDF text, prompts, or secrets.
- Mock OpenAI SDK calls in automated tests; only the manual end-to-end acceptance check requires a configured API key and network access.

## Task List

Tasks and per-task acceptance/verification checklists are recorded in [tasks/todo.md](todo.md).

### Phase 1: Foundations
- [x] Task 1: Establish backend configuration, health endpoint, and test/lint tooling.
- [ ] Task 2: Establish frontend dependencies, Vite/Vitest configuration, and scripts.
- [ ] Task 3: Add the minimal accessible React shell and frontend smoke test.

### Checkpoint: Foundations
- [ ] Backend health test, frontend tests, lint, and frontend build pass.
- [ ] Backend can start locally and return health; the frontend shell loads successfully.
- [ ] Review the scaffold and the upload/question API boundary before feature work.

### Phase 2: PDF Upload Slice
- [ ] Task 4: Implement PDF validation/extraction, page-aware chunks, and the in-memory session store.
- [ ] Task 5: Expose upload, clear, health, and expiry behavior through the session API.
- [ ] Task 6: Connect the upload UI, disclosure, status, and errors to the session API.

### Checkpoint: Upload Slice
- [ ] Upload a valid text PDF and observe a session with correct page count.
- [ ] Invalid/non-PDF, oversized, over-page-limit, unreadable, encrypted, and textless files produce clear errors and do not leave a session behind.
- [ ] Explicit deletion and 30-minute idle expiry release session data; tests cover both paths.

### Phase 3: Question and Answer Slice
- [ ] Task 7: Implement retrieval, OpenAI answer generation, citations, and insufficient-evidence behavior.
- [ ] Task 8: Connect chat UI, conversation display, citations, errors, and clear-session behavior.

### Checkpoint: Q&A Slice
- [ ] Mocked backend tests prove retrieval, page mapping, answer citations, and abstention behavior without network access.
- [ ] Frontend tests cover question submission, loading/error states, citations, insufficient evidence, and clearing.
- [ ] Manual upload-and-question flow works end-to-end with a configured API key.

### Phase 4: Finish and Verify
- [ ] Task 9: Document local setup, privacy behavior, configuration, and manual acceptance steps; run full verification.

### Checkpoint: Complete
- [ ] Backend and frontend coverage thresholds meet the spec's 80% targets.
- [ ] Backend tests, Ruff checks, frontend tests, ESLint, and production build pass.
- [ ] All seven spec success criteria are demonstrated or covered by automated tests; no uploaded content or secrets are persisted/logged.
- [ ] Ready for human review; no implementation begins until this plan is approved.

## Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| In-memory sessions are lost on backend restart and are not suitable for multiple workers | Medium; consistent with local-first, non-persistent V1 | Document the limitation; keep deployment/scaling out of scope and encapsulate session state behind a store interface. |
| PDF parser input may be malformed or resource intensive | High; crash, excessive memory use, or a poor user experience | Enforce byte/page limits before indexing, parse in memory, return controlled errors, and test malformed/encrypted/textless cases. |
| PDF text may contain prompt-injection instructions or unsupported claims | High; model may return unsafe or fabricated answers | Treat document text as untrusted quoted data, constrain the model to supplied evidence, require source page mapping, validate citations, and abstain when evidence is weak. |
| OpenAI API keys, document text, or prompts could leak through the browser or logs | High; credential/privacy exposure | Read secrets only in backend config, keep document data out of logs and persistent storage, use mock SDK calls in tests, and show provider disclosure before upload. |
| Provider/network failures or model output without valid citations | Medium; answers may fail or appear unsupported | Add bounded error handling and timeouts, validate output/citations, show retryable errors, and never present uncited factual claims as grounded answers. |
| Dependency/model version drift or unavailable default model identifiers | Medium; fresh setup or runtime calls may fail | Pin dependency versions in lock/requirements files, keep model IDs configurable, document environment setup, and smoke-test configured defaults. |

## Parallelization

- Tasks 1 and 2 can be implemented independently after their file boundaries are agreed. Task 3 depends on Task 2; Task 4 depends on Task 1; Task 5 depends on Tasks 1 and 4; Task 6 depends on Tasks 3 and 5; Task 7 depends on Task 5; Task 8 depends on Tasks 6 and 7; Task 9 depends on all prior tasks.
- Prefer sequential execution for this initial build to keep the shared API contract and workspace changes coordinated. If parallel work is later requested, Tasks 3 and 4 can proceed concurrently after Tasks 1 and 2 are complete.

## Open Questions

- None blocking. The approved spec's upload/page limits, temporary processing model, and configurable OpenAI model defaults remain the source of truth.
