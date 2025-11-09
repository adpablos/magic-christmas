# MagicMessage 🎄✨

AI-powered personalized Christmas video messages for children, featuring Santa Claus and the Three Wise Men.

## Overview

MagicMessage creates immersive, realistic video messages where Santa Claus or the Three Wise Men speak directly to children with personalized content. Parents fill out a simple form, and our AI generates a high-quality, emotionally engaging video message.

## Features

- **Two Character Options**: Santa Claus or Three Wise Men
- **Personalized Content**: Custom messages based on child's name, age, achievements, and wishes
- **High-Quality Output**: HD 1080p video with realistic voice synthesis and lip-sync
- **Fast Generation**: Complete video in under 2 minutes
- **Privacy-Focused**: No long-term storage of personal data

## Architecture

### Frontend
- **Framework**: Next.js 14+ (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Deployment**: Vercel

### Backend
- **Framework**: FastAPI (Python)
- **APIs**:
  - ElevenLabs (Text-to-Speech)
  - HeyGen (Avatar Video Generation)
- **Deployment**: Railway

## Project Structure

```
magic-christmas/
├── frontend/           # Next.js application
│   ├── app/           # Next.js app router
│   ├── components/    # React components
│   ├── lib/           # Utilities and API clients
│   └── public/        # Static assets
├── backend/           # Python FastAPI application
│   ├── app/           # Application code
│   ├── services/      # External API integrations
│   └── models/        # Data models
└── docs/              # Documentation
```

## Getting Started

### Prerequisites

- Node.js 18+
- Python 3.11+
- API keys for ElevenLabs and HeyGen

### Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env.local
# Add your backend API URL to .env.local
npm run dev
```

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Add your API keys to .env
uvicorn app.main:app --reload
```

## API Endpoints

### POST /api/generate-video
Generate a personalized video message.

**Request Body:**
```json
{
  "character": "santa|wisemen",
  "name": "María",
  "age": 7,
  "achievement": "learned to ride a bike",
  "wish": "wants a dollhouse",
  "tone": "warm|cheerful|gentle",
  "message": "Optional message from parents"
}
```

**Response:**
```json
{
  "job_id": "uuid-string",
  "status": "processing"
}
```

### GET /api/video-status/{job_id}
Check video generation status.

**Response:**
```json
{
  "status": "pending|processing|done|error",
  "video_url": "https://...",
  "error": "error message if failed"
}
```

## Environment Variables

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Backend (.env)
```
ELEVENLABS_API_KEY=your_key_here
HEYGEN_API_KEY=your_key_here
AWS_ACCESS_KEY_ID=optional_for_s3
AWS_SECRET_ACCESS_KEY=optional_for_s3
AWS_BUCKET_NAME=optional_for_s3
```

## Deployment

### Frontend (Vercel)
1. Connect your repository to Vercel
2. Set environment variables in Vercel dashboard
3. Deploy automatically on push to main branch

### Backend (Railway)
1. Connect your repository to Railway
2. Set environment variables in Railway dashboard
3. Configure start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

## Technology Stack

- **Frontend**: Next.js, React, TypeScript, Tailwind CSS
- **Backend**: Python, FastAPI, Pydantic
- **AI Services**: ElevenLabs (TTS), HeyGen (Avatar)
- **Storage**: Optional AWS S3
- **Deployment**: Vercel + Railway

## Cost Considerations

- Target: <$1 per video
- ElevenLabs: ~$0.30 per minute of audio
- HeyGen: ~$0.50-0.70 per video
- S3 Storage: Minimal (<$0.05/video)

## Contributing

This is a private project for personal use and portfolio presentation.

## License

Private - All rights reserved

## Support

For questions or issues, please contact the project maintainer.
