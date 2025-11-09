# Claude Code Session Guide

This file helps Claude Code quickly understand the MagicMessage project structure and workflow.

## Project Overview

**MagicMessage**: AI-powered personalized Christmas video messages
- **Frontend**: Next.js 14 (TypeScript, Tailwind CSS)
- **Backend**: FastAPI (Python 3.11)
- **APIs**: ElevenLabs (TTS), HeyGen (Avatar video)
- **Quality**: 10.00/10 Pylint, 52 passing tests

## Quick Commands

### Backend (FastAPI)

```bash
cd backend

# Setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Development
make run          # Start server (port 8000)
make test         # Run test suite
make lint         # Run linters (Ruff + Pylint)
make format       # Auto-format code

# Manual commands
uvicorn app.main:app --reload
pytest
ruff check app/ --fix
pylint app/ --disable=C0114,C0115,C0116,R0903,W0718 --max-line-length=120
```

### Frontend (Next.js)

```bash
cd frontend

# Setup
npm install

# Development
npm run dev       # Start dev server (port 3000)
npm run build     # Production build
npm run lint      # ESLint
```

## Code Structure

### Backend (`backend/`)

```
app/
├── api/
│   └── routes.py          # API endpoints
├── core/
│   └── config.py          # Settings (Pydantic)
├── models/
│   └── video.py           # Data models
├── services/
│   ├── elevenlabs.py      # TTS integration
│   ├── heygen.py          # Video generation
│   ├── script_generator.py # Personalized scripts
│   └── storage.py         # S3 upload (optional)
└── main.py                # FastAPI app

tests/
├── conftest.py            # Fixtures
├── test_models.py         # Validation tests
├── test_script_generator.py
├── test_services.py       # External API mocks
└── test_api.py            # Endpoint tests
```

### Frontend (`frontend/`)

```
app/
├── layout.tsx             # Root layout
├── page.tsx               # Main page
└── globals.css            # Global styles

components/
├── CharacterSelector.tsx  # Santa/Wise Men picker
├── VideoForm.tsx          # Input form
└── VideoPlayer.tsx        # Progress + video display

lib/
└── api.ts                 # API client

types/
└── index.ts               # TypeScript types
```

## API Flow

1. **POST /api/generate-video** → Returns `job_id`
2. **GET /api/video-status/{job_id}** → Poll until `status: "done"`
3. Download video from `video_url`

### Video Generation Pipeline

```
User Input → Script Generation → ElevenLabs (TTS) →
S3 Upload (optional) → HeyGen (Avatar) → Video URL
```

## Code Quality Standards

### Python

- **Linters**: Ruff + Pylint (10.00/10 required)
- **Formatting**: Ruff format
- **Type hints**: Required for functions
- **Docstrings**: Module and class level
- **Imports**: stdlib → third-party → local
- **Line length**: 120 chars

### TypeScript

- **Linter**: ESLint (Next.js config)
- **Type safety**: Strict mode enabled
- **Components**: Functional with hooks
- **State**: React useState (simple, no global state)

## Testing

### Backend Tests

- **52 tests** total
- **Mocking**: All external APIs mocked
- **Async**: Use `@pytest.mark.asyncio`
- **Fixtures**: Defined in `conftest.py`
- **Run**: `make test` or `pytest`

Example test:

```python
def test_valid_request(sample_video_request):
    request = VideoRequest(**sample_video_request)
    assert request.character == Character.SANTA
```

### Frontend Testing

Currently manual testing (checklist in `frontend/TESTING.md`).

## Common Tasks

### Add New Endpoint

1. Add route in `backend/app/api/routes.py`
2. Add models in `backend/app/models/video.py` (if needed)
3. Add tests in `backend/tests/test_api.py`
4. Run `make lint` and `make test`

### Modify Script Templates

Edit `backend/app/services/script_generator.py`:
- `_generate_santa_script()` for Santa
- `_generate_wisemen_script()` for Wise Men

### Add Frontend Component

1. Create in `frontend/components/`
2. Import in `frontend/app/page.tsx`
3. Update types in `frontend/types/index.ts` if needed

### Update Dependencies

```bash
# Backend
cd backend
pip install <package>
pip freeze > requirements.txt

# Frontend
cd frontend
npm install <package>
# package.json auto-updates
```

## Environment Variables

### Backend (`.env`)

```
ELEVENLABS_API_KEY=required
HEYGEN_API_KEY=required
AWS_ACCESS_KEY_ID=optional
AWS_SECRET_ACCESS_KEY=optional
CORS_ORIGINS=http://localhost:3000
```

### Frontend (`.env.local`)

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Deployment

### Backend → Railway

- Auto-deploys from git push
- Set env vars in Railway dashboard
- Uses `Dockerfile` or `railway.json`

### Frontend → Vercel

- Auto-deploys from git push
- Set `NEXT_PUBLIC_API_URL` in Vercel
- Uses Next.js auto-detection

## Troubleshooting

### Import Errors (Backend)

```bash
# Ensure venv activated
source venv/bin/activate
pip install -r requirements.txt
```

### Port Already in Use

```bash
# Backend (8000)
lsof -ti:8000 | xargs kill -9

# Frontend (3000)
lsof -ti:3000 | xargs kill -9
```

### Linting Fails

```bash
# Auto-fix most issues
ruff check app/ --fix
ruff format app/

# Check what's left
make lint
```

### Tests Fail

```bash
# Run specific test
pytest tests/test_api.py::TestHealthEndpoint::test_health_check -vv

# Skip tests
pytest -k "not test_name"

# Show print statements
pytest -s
```

## Code Patterns

### Adding External Service

1. Create service in `app/services/`
2. Initialize in `__init__.py`
3. Use `httpx.AsyncClient` for HTTP
4. Handle errors with try/except
5. Add logging with `logger = logging.getLogger(__name__)`
6. Mock in tests

Example:

```python
class MyService:
    def __init__(self):
        self.api_key = settings.my_api_key

    async def call_api(self, data: str) -> str:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json={"data": data})
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError as e:
            logger.error("API failed: %s", e)
            raise
```

### Frontend API Call

```typescript
// In components
const [loading, setLoading] = useState(false);

const handleSubmit = async (data) => {
  setLoading(true);
  try {
    const result = await videoApi.generateVideo(data);
    // Handle result
  } catch (error) {
    console.error('Error:', error);
  } finally {
    setLoading(false);
  }
};
```

## Documentation

- **README.md**: Quick start and overview
- **backend/TESTING.md**: How to run/write tests
- **frontend/TESTING.md**: Manual testing checklist
- **docs/**: Detailed deployment and API docs
- **This file**: Quick reference for Claude Code

## Git Workflow

- **Branch**: `claude/magicmessage-prd-setup-011CUwYNgZ7r7nwhadxyQnzL`
- **Commits**: Clear, descriptive messages
- **Before push**: Run `make lint` and `make test`

## Quality Checklist

Before committing:

- [ ] Ruff passes (`ruff check app/`)
- [ ] Pylint 10.00/10 (`make lint`)
- [ ] All tests pass (`make test`)
- [ ] No console.log in frontend (except errors)
- [ ] Types defined for new functions
- [ ] Docstrings added for new modules/classes

## Notes for Claude

- **Keep it simple**: Remove redundant code, prefer clarity
- **Test everything**: Add tests for new features
- **Type safe**: Use Pydantic (backend) and TypeScript (frontend)
- **Mock external APIs**: Never call real APIs in tests
- **Logging over print**: Use `logger.error()` not `print()`
- **Modern Python**: Use `X | None` instead of `Optional[X]`

Last updated: After code simplification and quality improvements
