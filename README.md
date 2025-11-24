# MagicMessage

AI-powered personalized Christmas video messages from Santa Claus.

## What It Does

Parents fill out a form with their child's details. The system generates:
1. Personalized script (OpenAI GPT-4o mini)
2. Voice audio (ElevenLabs TTS)
3. Talking avatar video (HeyGen)
4. Email notification when ready

Videos are ~60-90 seconds, 720p, featuring Santa speaking directly to the child in English.

## Architecture

```
User submits form
   ↓
Backend creates job in Supabase
   ↓
Sends confirmation email (Resend)
   ↓
Generates script → audio → video (background)
   ↓
HeyGen sends webhook when done
   ↓
Completion email sent with video link
```

**Current System:**
- **Async processing**: Webhooks instead of polling (no timeouts!)
- **Persistent storage**: Supabase PostgreSQL
- **Email notifications**: Resend
- **Local webhooks**: Smee.io for development

**Tech Stack:**
- Backend: FastAPI + Python 3.11
- Frontend: Next.js 14 + TypeScript
- Database: Supabase (PostgreSQL)
- Email: Resend
- APIs: OpenAI, ElevenLabs, HeyGen
- Storage: AWS S3 (optional)

## Quick Start

### 1. Setup Backend Services

Follow the **[Complete Setup Guide](backend/SETUP_GUIDE.md)** to configure:
- Supabase (database)
- Resend (email)
- HeyGen webhooks (Smee.io)

Or use the **[Quick Start Guide](backend/QUICK_START.md)** for a 10-minute setup.

### 2. Install & Run

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# Configure .env (see SETUP_GUIDE.md)
make run
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**Smee Proxy** (for local webhook development):
```bash
smee --url https://smee.io/YOUR-CHANNEL --path /api/webhook/heygen --port 8000
```

See **[Smee Setup Guide](backend/SMEE_SETUP.md)** for detailed webhook configuration.

### 3. Access

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Environment Variables

### Backend `.env`

```bash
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
HEYGEN_TALKING_PHOTO_ID_WISEMAN=your_wiseman_avatar_id
HEYGEN_WEBHOOK_SECRET=whsec_...

# ElevenLabs
ELEVENLABS_API_KEY=6fbd...
ELEVENLABS_VOICE_ID_SANTA=MDLAMJ...
ELEVENLABS_VOICE_ID_WISEMAN=JGBdjW...

# AWS S3 (Optional)
AWS_ACCESS_KEY_ID=AKIAU...
AWS_SECRET_ACCESS_KEY=HUbU7...
AWS_BUCKET_NAME=magicmessage-videos
AWS_REGION=us-east-1
```

### Frontend `.env.local`

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Project Structure

```
magic-christmas/
├── backend/
│   ├── app/
│   │   ├── api/routes.py          # API endpoints + webhook handler
│   │   ├── core/config.py         # Settings
│   │   ├── models/video.py        # Pydantic models
│   │   ├── services/
│   │   │   ├── script_generator.py  # OpenAI script generation
│   │   │   ├── elevenlabs.py        # TTS
│   │   │   ├── heygen.py            # Video generation
│   │   │   ├── supabase_service.py  # Database
│   │   │   ├── email_service.py     # Resend emails
│   │   │   └── storage.py           # S3 (optional)
│   │   └── templates/emails/        # Email templates
│   ├── scripts/
│   │   ├── test_supabase.py         # Test Supabase connection
│   │   ├── test_resend.py           # Test email sending
│   │   └── register_heygen_webhook.py
│   ├── SETUP_GUIDE.md               # Complete setup instructions
│   ├── QUICK_START.md               # Fast 10-min setup
│   └── SMEE_SETUP.md                # Webhook development setup
├── frontend/
│   ├── app/
│   │   ├── page.tsx                 # Main form
│   │   └── video/[id]/page.tsx      # Video viewing page
│   ├── components/
│   │   ├── CharacterSelector.tsx
│   │   ├── VideoForm.tsx
│   │   └── VideoPlayer.tsx
│   └── lib/api.ts                   # API client
└── Claude.md                        # Development guide for Claude Code
```

## Testing

**Backend:**
```bash
cd backend
make test    # 52 tests
make lint    # Pylint 10.00/10
```

**Frontend:**
```bash
cd frontend
npm run lint
```

## API Endpoints

### POST /api/generate-video
Submit video request (returns `job_id`, sends confirmation email)

### GET /api/video-status/{job_id}
Check job status

### GET /api/video/{job_id}
View completed video (frontend page)

### POST /api/webhook/heygen
HeyGen webhook handler (processes video completion)

See **[API Documentation](http://localhost:8000/docs)** when backend is running.

## How It Works

1. **User submits form** with child's name, age, achievement, wish, and email
2. **Backend creates job** in Supabase with `pending` status
3. **Confirmation email sent** immediately
4. **Background processing starts:**
   - Generate personalized script (OpenAI)
   - Convert to speech (ElevenLabs)
   - Upload audio to S3 (optional) or use temp URL
   - Create video with avatar (HeyGen)
5. **HeyGen calls webhook** when video is ready (5-10 min)
6. **Backend updates job status** to `completed`
7. **Completion email sent** with video link
8. **User clicks link** and watches personalized video

## Development

For active development, see **[Claude.md](Claude.md)** for:
- Code structure and patterns
- Testing guidelines
- Common tasks
- Quality standards

## Documentation

- **[Complete Setup Guide](backend/SETUP_GUIDE.md)** - Supabase, Resend, Webhooks
- **[Quick Start](backend/QUICK_START.md)** - 10-minute setup
- **[Smee Setup](backend/SMEE_SETUP.md)** - Local webhook development
- **[Claude.md](Claude.md)** - Development guide for Claude Code
- **API Docs** - http://localhost:8000/docs (auto-generated)

## Current Status

- ✅ OpenAI GPT-4o mini integration
- ✅ ElevenLabs TTS with Spanish voices
- ✅ HeyGen talking photo avatars (720p)
- ✅ Webhook-based async processing
- ✅ Supabase job persistence
- ✅ Resend email notifications
- ✅ Video viewing page
- ✅ 52 passing tests, 10/10 code quality
- 🚧 Production deployment (pending)

## Cost Estimate

Per video (~$0.95):
- OpenAI: ~$0.01
- ElevenLabs: ~$0.30
- HeyGen: ~$0.60
- S3: ~$0.04

## License

Private - All rights reserved
