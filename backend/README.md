# MagicMessage Backend

FastAPI backend for MagicMessage - AI-powered personalized Christmas video generation.

## Features

- RESTful API for video generation
- Integration with ElevenLabs (Text-to-Speech)
- Integration with HeyGen (Avatar Video Generation)
- Script generation with personalization
- Optional S3 storage for media files
- Background job processing

## Prerequisites

- Python 3.11+
- ElevenLabs API key
- HeyGen API key
- AWS credentials (optional, for S3 storage)

## Local Development

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

4. Run the development server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Environment Variables

See `.env.example` for all required environment variables.

Required:
- `ELEVENLABS_API_KEY`: Your ElevenLabs API key
- `HEYGEN_API_KEY`: Your HeyGen API key

Optional:
- `AWS_ACCESS_KEY_ID`: AWS access key for S3 storage
- `AWS_SECRET_ACCESS_KEY`: AWS secret key for S3 storage
- `AWS_BUCKET_NAME`: S3 bucket name for video storage

## Deployment

### Railway

1. Connect your repository to Railway
2. Set environment variables in Railway dashboard
3. Railway will automatically detect and use the `railway.json` configuration
4. The application will be deployed automatically

### Docker

Build and run with Docker:
```bash
docker build -t magicmessage-backend .
docker run -p 8000:8000 --env-file .env magicmessage-backend
```

## API Endpoints

### POST /api/generate-video
Initiate video generation process.

### GET /api/video-status/{job_id}
Check the status of a video generation job.

### GET /api/health
Health check endpoint.

## Project Structure

```
backend/
├── app/
│   ├── api/              # API routes
│   ├── core/             # Core configuration
│   ├── models/           # Pydantic models
│   └── services/         # External service integrations
├── tests/                # Test files
├── requirements.txt      # Python dependencies
└── Dockerfile           # Docker configuration
```

## Testing

Run tests:
```bash
pytest
```

## License

Private - All rights reserved
