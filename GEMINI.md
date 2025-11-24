# MagicMessage - Gemini Context

This document provides the necessary context, conventions, and operational workflows for Gemini to work effectively on the MagicMessage project.

## 1. Project Overview

**MagicMessage** generates AI-powered personalized Christmas video messages from Santa Claus.
*   **Core Function:** User submits a form → Backend orchestrates AI generation (Script -> Audio -> Video) → User receives email with video link.
*   **Architecture:** Async webhook-based processing.
*   **Quality Target:** 10.00/10 Pylint score, 100% test pass rate.

### Tech Stack

| Layer | Technology | Details |
| :--- | :--- | :--- |
| **Frontend** | Next.js 14 | App Router, TypeScript, Tailwind CSS, React 18 |
| **Backend** | FastAPI | Python 3.11, Pydantic, Uvicorn |
| **Database** | Supabase | PostgreSQL |
| **AI Services** | OpenAI, ElevenLabs, HeyGen | GPT-4o mini, TTS, Talking Avatar |
| **Infra** | Resend, S3 (Optional) | Email notifications, Asset storage |

## 2. Operational Commands

### Backend (`/backend`)

*   **Setup:**
    ```bash
    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```
*   **Run Server:** `make run` (Starts on `http://localhost:8000`)
*   **Test:** `make test` (Runs Pytest with coverage)
*   **Lint:** `make lint` (Runs Ruff + Pylint)
    *   *Strictness:* Pylint must maintain 10.00/10.
    *   *Pylint Flags:* `--disable=C0114,C0115,C0116,R0903,W0718 --max-line-length=120`
*   **Format:** `make format` (Auto-formats with Ruff)

### Frontend (`/frontend`)

*   **Setup:** `npm install`
*   **Run Server:** `npm run dev` (Starts on `http://localhost:3000`)
*   **Lint:** `npm run lint` (ESLint)
*   **Build:** `npm run build`

## 3. Coding Standards & Conventions

### Python (Backend)

*   **Style:** Follow PEP 8 via **Ruff** and **Pylint**.
*   **Type Hints:** **Required** for all function arguments and return values.
*   **Syntax:** Use modern Python 3.10+ syntax (e.g., `str | None` instead of `Optional[str]`).
*   **Docstrings:** Required for modules and classes.
*   **Logging:** Use `logging.getLogger(__name__)`. **DO NOT** use `print()` statements in production code.
*   **Imports:** Group by: Standard Lib → Third Party → Local App.
*   **Error Handling:** Use `try/except` blocks with specific exceptions. Raise `HTTPException` for API errors.

### TypeScript (Frontend)

*   **Style:** Functional components with Hooks (`useState`, `useEffect`).
*   **Type Safety:** **Strict mode enabled**. Define interfaces/types in `types/index.ts`.
*   **State:** Minimize global state; prefer local state or React Context if strictly necessary.
*   **UI:** Tailwind CSS for styling.

## 4. Development Workflows

### Adding a New External Service
1.  Create a new file in `backend/app/services/`.
2.  Define a class initialized with settings from `backend/app/core/config.py`.
3.  Use `httpx.AsyncClient` for HTTP requests.
4.  **Crucial:** Mock this service in `backend/tests/conftest.py` to ensure tests don't hit real APIs.
5.  Add tests in `backend/tests/test_services.py`.

### Modifying the API
1.  Update Pydantic models in `backend/app/models/video.py`.
2.  Update/Add route in `backend/app/api/routes.py`.
3.  Add comprehensive tests in `backend/tests/test_api.py`.
4.  Verify with `make lint` and `make test`.

### Git & Quality Checklist
**Before finalizing any task, ensure:**
- [ ] **Linting:** `ruff check app/` passes and `make lint` scores 10.00/10.
- [ ] **Tests:** `make test` passes (52+ tests).
- [ ] **Cleanliness:** No debug print statements or commented-out code.
- [ ] **Types:** All new code is fully typed.

## 5. Agent Mandates

*   **Simplicity:** Prefer clear, readable code over clever one-liners. Remove redundant code.
*   **Safety:** Never commit API keys or secrets. Use environment variables.
*   **Testing:** Treat tests as first-class citizens. **Never** break the build. if you change logic, update the tests.
*   **Mocking:** **NEVER** write tests that call external APIs (OpenAI, HeyGen, etc.) directly. Always use mocks.
*   **Autonomy:** If a tool fails (e.g., linting error), fix it immediately. Do not ask the user for permission to fix syntax errors.

## 6. Directory Structure Reference

```
backend/
├── app/
│   ├── api/routes.py          # Endpoints & Webhooks
│   ├── core/config.py         # Env vars & Settings
│   ├── models/                # Pydantic Models
│   ├── services/              # Business Logic & API Clients
│   └── main.py                # App Entrypoint
├── tests/                     # Pytest Suite (Mocks in conftest.py)
└── Makefile                   # Task Runner

frontend/
├── app/                       # Next.js App Router
├── components/                # React Components
├── lib/api.ts                 # Backend API Client
└── types/                     # TypeScript Interfaces
```