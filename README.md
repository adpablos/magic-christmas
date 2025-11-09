# MagicMessage 🎄✨

AI-powered personalized Christmas video messages featuring Santa Claus and the Three Wise Men.

## Features

- **Two Characters**: Santa Claus or Three Wise Men
- **Personalized Scripts**: Based on child's name, age, achievements, and wishes
- **HD Video**: 1080p with realistic voice synthesis and lip-sync
- **Fast**: Complete video in under 2 minutes
- **Privacy-Focused**: No long-term data storage

## Quick Start

### Prerequisites

- Node.js 18+ and Python 3.11+
- API keys: [ElevenLabs](https://elevenlabs.io/) and [HeyGen](https://heygen.com/)

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your API keys
uvicorn app.main:app --reload
```

Backend runs at `http://localhost:8000`

### Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Frontend runs at `http://localhost:3000`

## Architecture

```
┌─────────┐      ┌─────────┐      ┌──────────┐
│ Next.js │─────▶│ FastAPI │─────▶│ External │
│ Frontend│      │ Backend │      │   APIs   │
└─────────┘      └─────────┘      └──────────┘
                                   ├ ElevenLabs (TTS)
                                   ├ HeyGen (Avatar)
                                   └ S3 (Optional)
```

**Frontend**: Next.js 14, TypeScript, Tailwind CSS
**Backend**: FastAPI, Python 3.11, Pydantic
**APIs**: ElevenLabs (TTS), HeyGen (Avatar video), S3 (optional storage)

## API Endpoints

### POST /api/generate-video
Start video generation.

```json
{
  "character": "santa",
  "name": "María",
  "age": 7,
  "achievement": "learned to ride a bike",
  "wish": "wants a dollhouse",
  "tone": "warm"
}
```

Returns `job_id` for status checking.

### GET /api/video-status/{job_id}
Check generation status. Returns `video_url` when complete.

## Development

### Testing

```bash
# Backend tests
cd backend
make test           # or: pytest

# Frontend linting
cd frontend
npm run lint
```

### Code Quality

```bash
cd backend
make lint          # Ruff + Pylint
make format        # Auto-format
```

Current quality: **10.00/10** (Pylint), **52 tests** passing

## Deployment

### Backend → Railway

1. Connect repository to Railway
2. Set environment variables (see `backend/.env.example`)
3. Deploy automatically

### Frontend → Vercel

1. Connect repository to Vercel
2. Set `NEXT_PUBLIC_API_URL` to backend URL
3. Deploy automatically

See `docs/DEPLOYMENT.md` for detailed instructions.

## Project Structure

```
magic-christmas/
├── backend/          # FastAPI application
│   ├── app/
│   │   ├── api/     # Routes
│   │   ├── core/    # Config
│   │   ├── models/  # Data models
│   │   └── services/ # ElevenLabs, HeyGen, S3
│   └── tests/       # 52 tests
├── frontend/        # Next.js application
│   ├── app/         # Pages
│   ├── components/  # UI components
│   └── lib/         # API client
└── docs/            # Documentation
```

## Environment Variables

### Backend (.env)
```
ELEVENLABS_API_KEY=your_key
HEYGEN_API_KEY=your_key
AWS_ACCESS_KEY_ID=optional
AWS_SECRET_ACCESS_KEY=optional
```

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Cost

Target: <$1 per video
- ElevenLabs: ~$0.30
- HeyGen: ~$0.60
- S3: ~$0.05

## License

Private - All rights reserved

## Support

For issues, check the documentation in `docs/` or review the API docs at `http://localhost:8000/docs`.
