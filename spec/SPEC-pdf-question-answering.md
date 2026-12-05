# Spec: PDF Question-Answering App — V1

## Objective

Build a local-first web app that lets a user upload one PDF and ask questions about its contents. The frontend provides upload, processing status, chat, and answer citations; the backend extracts and indexes the PDF and generates answers grounded in its text.

**User story:** As a user with a text-based PDF, I can upload it, ask questions in plain language, inspect the cited page(s), and remove the document/session when finished.

**V1 assumptions:**
- Single-user use without accounts; one active PDF per browser session.
- PDFs contain selectable text. Scanned/image-only PDFs and OCR are deferred.
- Maximum upload is 25 MiB and 200 pages; requests outside these limits receive clear errors.
- The backend keeps document text, chunks, embeddings, and conversation state in memory only. Session data expires after 30 minutes of inactivity and can be explicitly cleared.
- The app sends extracted text and user questions to the configured OpenAI API. The UI must disclose this before upload; provider-side handling follows the user's OpenAI account and applicable provider policies.
- Local development is the V1 target. Deployment setup is out of scope.

## Tech Stack

- Frontend: TypeScript, React 19, Vite 6, Vitest, React Testing Library, and Vitest's V8 coverage provider.
- Backend: Python 3.12+, FastAPI, Pydantic, Uvicorn, pytest, pytest-cov, Ruff.
- PDF text extraction: PyMuPDF.
- AI: OpenAI Python SDK; chat and embedding model names are configurable using `OPENAI_CHAT_MODEL` and `OPENAI_EMBEDDING_MODEL` (initial defaults: `gpt-4.1-mini` and `text-embedding-3-small`).
- No database or persistent file store in V1; per-session state is in backend memory.

## Commands

Run the backend and frontend in separate terminals, each starting from the repository root.

**Backend terminal:**

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

In another backend terminal, activate the environment and run checks:

```sh
cd backend
source .venv/bin/activate
pytest --cov=app --cov-report=term-missing
ruff check .
ruff format --check .
```

**Frontend terminal:**

```sh
cd frontend
npm ci
npm run dev
```

In another frontend terminal, run checks and build:

```sh
cd frontend
npm run test -- --run --coverage
npm run lint
npm run build
```

The backend reads `OPENAI_API_KEY`, `OPENAI_CHAT_MODEL`, and `OPENAI_EMBEDDING_MODEL` from its environment. The frontend reads `VITE_API_BASE_URL`; local development defaults to the local FastAPI server. Secrets must never be exposed to the frontend bundle.

## Project Structure

```text
frontend/
  src/
    components/       → Upload, chat, status, and citation UI
    api/              → Typed backend client
    App.tsx           → Application composition and session state
    main.tsx          → Frontend entry point
  tests/              → Component and frontend behavior tests
backend/
  app/
    api/              → Upload, question, and session endpoints
    services/         → PDF extraction, chunking, retrieval, and answer generation
    schemas/          → Request and response models
    main.py           → FastAPI application and configuration
  tests/              → API and service unit/integration tests
spec/
  SPEC-pdf-question-answering.md → Approved V1 product and engineering contract
```

## Code Style

Use typed, small functions; descriptive `snake_case` names in Python and `camelCase` names in TypeScript. Keep HTTP concerns in API handlers and document/AI logic in services. Validate input at boundaries and return actionable, non-sensitive errors.

Example backend style:

```python
from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    session_id: str = Field(min_length=1)
    question: str = Field(min_length=1, max_length=4_000)
```

Formatting is enforced with Ruff for Python and the configured ESLint rules for TypeScript. Do not log extracted PDF text, API keys, or full prompts.

## Testing Strategy

- Frontend: Vitest and React Testing Library for upload states, chat interactions, citations, errors, and session clearing.
- Backend unit tests: PDF validation/text extraction, chunk-to-page mapping, retrieval, prompt/context assembly, answer/source mapping, and expiration behavior. Mock OpenAI calls; unit tests must not require network access or a real API key.
- Backend integration tests: FastAPI endpoints with temporary in-memory session state and mocked AI responses.
- Coverage target: at least 80% line coverage for backend services and frontend application logic; exclude generated files and configuration.
- Manual acceptance check: upload a small text PDF, ask a question whose answer appears in it, verify page citation, ask an unanswerable question and verify the app says the PDF does not provide enough information, then clear the session.

## Boundaries

- **Always:** Keep the OpenAI API key on the backend; disclose that document text/questions are sent to OpenAI; validate MIME type, file signature, byte size, page count, and extracted text; constrain answers to retrieved PDF content; include page citations for factual answers; provide a clear unsupported/insufficient-evidence response; keep session data temporary; run tests before considering a change complete.
- **Ask first:** Adding accounts, persistent storage, another AI provider, OCR, multi-document collections, new dependencies outside the listed stack, production hosting/deployment, or changing the upload/page limits.
- **Never:** Persist uploaded PDFs or extracted text in V1; expose secrets in frontend code or logs; claim an answer is supported when no cited source was found; accept non-PDF uploads; silently retain expired session data.

## Success Criteria

1. A user can upload a valid text-based PDF up to 25 MiB and 200 pages and see processing success or a specific actionable validation error.
2. The backend extracts page-aware text, creates a temporary searchable representation, and answers a question using only relevant document context.
3. Every answer containing document facts includes at least one source page citation; when evidence is insufficient, the app clearly says so rather than inventing an answer.
4. The frontend supports upload progress/state, question submission, answer display, citations, backend/API errors, and explicit session clearing.
5. The backend does not write uploaded content, extracted text, prompts, or API keys to persistent storage or logs; in-memory session state expires after 30 minutes idle.
6. The UI discloses OpenAI processing before upload and never exposes the API key to the browser.
7. Frontend tests, backend tests, lint/format checks, and production frontend build pass using the commands above; stated coverage thresholds are met.

## Out of Scope (Deferred)

- OCR and scanned/image-only PDF support — requires an OCR engine and separate accuracy/latency decisions.
- User accounts, saved document libraries, and persistent chat history — intentionally excluded from temporary single-user V1.
- Multiple PDFs per session and cross-document search — expands indexing and source attribution behavior.
- Production deployment, monitoring, and scaling — V1 is local-first.
- Additional model providers and selectable models — keep the provider configuration replaceable, but implement OpenAI only.

## Open Questions

- None blocking for V1. Confirm or adjust the stated upload limits and model defaults during spec review if they do not fit the intended usage.
