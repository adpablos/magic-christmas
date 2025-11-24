# Claude Code Session Guide

This file helps Claude Code quickly understand the MagicMessage project structure and workflow.

## Project Overview

**MagicMessage**: AI-powered personalized Christmas video messages from Santa Claus
- **Frontend**: Next.js 14 (TypeScript, Tailwind CSS) - English UI
- **Backend**: FastAPI (Python 3.11), webhook-based async processing
- **Database**: Supabase (PostgreSQL)
- **Email**: Resend
- **APIs**: OpenAI (GPT-4o mini), ElevenLabs (TTS), HeyGen (Avatar video)
- **Quality**: 10.00/10 Pylint, 52 passing tests
- **Character**: Santa only (English messages, Wise Men removed)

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
│   ├── script_generator.py  # OpenAI script generation
│   ├── elevenlabs.py        # TTS integration
│   ├── heygen.py            # Video generation (with callback_id)
│   ├── supabase_service.py  # Database operations
│   ├── email_service.py     # Resend email notifications
│   └── storage.py           # S3 upload (optional)
├── templates/
│   └── emails/              # HTML email templates
└── main.py                  # FastAPI app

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
├── page.tsx               # Main form page
├── video/[id]/page.tsx    # Video viewing page
└── globals.css            # Global styles

components/
├── VideoForm.tsx          # Input form (English, Santa hardcoded)
└── VideoPlayer.tsx        # Progress + video display (English)

lib/
└── api.ts                 # API client

types/
└── index.ts               # TypeScript types
```

## API Flow

1. **POST /api/generate-video** → Returns `job_id`, sends confirmation email
2. **Backend processes async** → Script → Audio → Video
3. **POST /api/webhook/heygen** → HeyGen calls when video ready
4. **Completion email sent** with video link
5. **GET /api/video/{job_id}** → User views video page
6. **GET /api/video-status/{job_id}** → Check status (optional)

### Video Generation Pipeline

```
User submits form with email
   ↓
Job created in Supabase (pending)
   ↓
Confirmation email sent (Resend)
   ↓
Background: Script (OpenAI) → Audio (ElevenLabs) → S3 upload (optional) → HeyGen (with callback_id)
   ↓
HeyGen webhook called (5-10 min later)
   ↓
Job updated to completed (Supabase)
   ↓
Completion email sent with video link
   ↓
User clicks link and watches video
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
- `generate_script()` generates English Santa messages
- Uses OpenAI GPT-4o mini for personalization
- Character hardcoded to Santa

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
# OpenAI
OPENAI_API_KEY=sk-proj-...

# Supabase
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJ...

# Resend
RESEND_API_KEY=re_...
RESEND_FROM_EMAIL=MagicMessage <onboarding@resend.dev>

# HeyGen
HEYGEN_API_KEY=sk_V2_hgu_...
HEYGEN_TALKING_PHOTO_ID_SANTA=acc8d...
HEYGEN_WEBHOOK_SECRET=whsec_...

# ElevenLabs
ELEVENLABS_API_KEY=6fbd...
ELEVENLABS_VOICE_ID_SANTA=MDLAMJ...

# AWS S3 (Optional)
AWS_ACCESS_KEY_ID=AKIAU...
AWS_SECRET_ACCESS_KEY=HUbU7...
AWS_BUCKET_NAME=magicmessage-videos
AWS_REGION=us-east-1

# Application
ENVIRONMENT=development
DEBUG=true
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

- **README.md**: Project overview and quick start
- **backend/SETUP_GUIDE.md**: Complete Supabase/Resend/webhook setup
- **backend/QUICK_START.md**: 10-minute setup guide
- **backend/SMEE_SETUP.md**: Local webhook development with Smee.io
- **http://localhost:8000/docs**: Auto-generated API documentation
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

Last updated: After Santa-only simplification and English UI update
