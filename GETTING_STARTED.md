# Getting Started with MagicMessage

Quick start guide to get MagicMessage running locally.

## Prerequisites

Before you begin, ensure you have:

- **Node.js** 18 or higher ([Download](https://nodejs.org/))
- **Python** 3.11 or higher ([Download](https://www.python.org/))
- **Git** ([Download](https://git-scm.com/))
- **API Keys**:
  - ElevenLabs API key ([Get one](https://elevenlabs.io/))
  - HeyGen API key ([Get one](https://heygen.com/))

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/magic-christmas.git
cd magic-christmas
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your API keys
nano .env  # or use your preferred editor
```

**Required environment variables**:
```env
ELEVENLABS_API_KEY=your_key_here
HEYGEN_API_KEY=your_key_here
```

**Start the backend**:
```bash
uvicorn app.main:app --reload
```

Backend will be running at `http://localhost:8000`

### 3. Frontend Setup

Open a new terminal window:

```bash
cd frontend

# Install dependencies
npm install

# Set up environment variables
cp .env.example .env.local
# The default settings should work for local development

# Start the development server
npm run dev
```

Frontend will be running at `http://localhost:3000`

### 4. Test the Application

1. Open `http://localhost:3000` in your browser
2. Select a character (Santa or Wise Men)
3. Fill in the form with test data:
   - Name: Test Child
   - Age: 7
   - Achievement: being awesome
   - Wish: wants a test gift
4. Click "Create Video"
5. Wait for the video to generate (~2 minutes)

## Project Structure

```
magic-christmas/
├── backend/              # Python FastAPI backend
│   ├── app/
│   │   ├── api/         # API routes
│   │   ├── core/        # Configuration
│   │   ├── models/      # Data models
│   │   └── services/    # External API services
│   ├── requirements.txt
│   └── .env.example
├── frontend/            # Next.js frontend
│   ├── app/            # Next.js pages
│   ├── components/     # React components
│   ├── lib/           # Utilities
│   ├── types/         # TypeScript types
│   └── package.json
└── docs/              # Documentation
```

## API Keys Setup

### ElevenLabs

1. Go to [ElevenLabs](https://elevenlabs.io/)
2. Sign up for an account
3. Navigate to your profile settings
4. Copy your API key
5. Add to `backend/.env` as `ELEVENLABS_API_KEY`

**Optional**: Configure specific voice IDs:
- Browse voices at https://elevenlabs.io/voice-library
- Copy voice IDs for Santa and Wise Man characters
- Add to `.env` as `ELEVENLABS_VOICE_ID_SANTA` and `ELEVENLABS_VOICE_ID_WISEMAN`

### HeyGen

1. Go to [HeyGen](https://heygen.com/)
2. Sign up for an account
3. Navigate to API settings
4. Copy your API key
5. Add to `backend/.env` as `HEYGEN_API_KEY`

**Optional**: Configure specific avatar IDs:
- Browse avatars in HeyGen dashboard
- Copy avatar IDs for Santa and Wise Man characters
- Add to `.env` as `HEYGEN_AVATAR_ID_SANTA` and `HEYGEN_AVATAR_ID_WISEMAN`

## Verify Setup

### Backend Health Check

```bash
curl http://localhost:8000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "magicmessage-api",
  "version": "1.0.0"
}
```

### API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation.

### Frontend

Visit `http://localhost:3000` - you should see the MagicMessage homepage.

## Common Issues

### Backend won't start

**Issue**: `ModuleNotFoundError: No module named 'fastapi'`

**Solution**: Ensure virtual environment is activated and dependencies are installed:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Frontend won't start

**Issue**: `Cannot find module 'next'`

**Solution**: Install dependencies:
```bash
npm install
```

### CORS errors

**Issue**: Frontend can't connect to backend

**Solution**: Check that `CORS_ORIGINS` in `backend/.env` includes `http://localhost:3000`:
```env
CORS_ORIGINS=http://localhost:3000
```

### API key errors

**Issue**: `401 Unauthorized` or API errors

**Solution**:
1. Verify API keys are correct in `backend/.env`
2. Check API key is active on provider's website
3. Ensure you have credits/quota available

## Next Steps

### For Development

1. Read the [Architecture Documentation](docs/ARCHITECTURE.md)
2. Review the [API Reference](docs/API.md)
3. Check out the code structure
4. Make your first modification

### For Deployment

1. Read the [Deployment Guide](docs/DEPLOYMENT.md)
2. Set up Vercel account for frontend
3. Set up Railway account for backend
4. Configure production environment variables

## Development Workflow

### Backend Development

1. Make changes to Python files
2. FastAPI auto-reloads (if using `--reload`)
3. Test at `http://localhost:8000/docs`

### Frontend Development

1. Make changes to React components
2. Next.js auto-reloads
3. View changes at `http://localhost:3000`

### Testing Changes End-to-End

1. Start both backend and frontend
2. Test the full flow from character selection to video download
3. Check browser console and terminal for errors

## Scripts

### Backend

```bash
# Run development server
uvicorn app.main:app --reload

# Run on different port
uvicorn app.main:app --reload --port 8001

# Run tests (when implemented)
pytest
```

### Frontend

```bash
# Development server
npm run dev

# Production build
npm run build

# Start production server
npm start

# Lint code
npm run lint
```

## Resources

- [Next.js Documentation](https://nextjs.org/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [ElevenLabs API Docs](https://docs.elevenlabs.io/)
- [HeyGen API Docs](https://docs.heygen.com/)
- [Tailwind CSS](https://tailwindcss.com/docs)

## Getting Help

If you encounter issues:

1. Check this guide
2. Review error messages carefully
3. Check API documentation at `/docs`
4. Verify environment variables
5. Check API key validity and quota

## What's Next?

Now that you have MagicMessage running:

- Customize the scripts in `backend/app/services/script_generator.py`
- Modify the UI in `frontend/components/`
- Add new features
- Deploy to production (see [DEPLOYMENT.md](docs/DEPLOYMENT.md))

Happy coding! 🎄✨
