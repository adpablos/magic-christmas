# MagicMessage Architecture

Technical architecture and design decisions for MagicMessage.

## System Overview

```
┌─────────────┐      ┌─────────────┐      ┌──────────────┐
│   Browser   │─────▶│   Next.js   │─────▶│   FastAPI    │
│             │      │  (Vercel)   │      │  (Railway)   │
└─────────────┘      └─────────────┘      └──────┬───────┘
                                                  │
                                    ┌─────────────┼─────────────┐
                                    │             │             │
                              ┌─────▼─────┐ ┌────▼─────┐ ┌────▼────┐
                              │ ElevenLabs│ │  HeyGen  │ │   S3    │
                              │    TTS    │ │  Avatar  │ │ Storage │
                              └───────────┘ └──────────┘ └─────────┘
```

## Component Architecture

### Frontend (Next.js)

**Technology Stack**:
- Next.js 14 (App Router)
- React 18
- TypeScript
- Tailwind CSS
- Axios

**Key Components**:

1. **CharacterSelector**:
   - Allows user to choose Santa or Wise Men
   - Visual card-based selection

2. **VideoForm**:
   - Guided form with validation
   - Real-time input validation
   - Character-specific messaging

3. **VideoPlayer**:
   - Progress tracking during generation
   - Video preview when complete
   - Download functionality

**State Management**:
- React useState for local component state
- No global state management (not needed for current scope)

**API Communication**:
- Axios client with base URL configuration
- Polling mechanism for video status
- Error handling and retry logic

### Backend (FastAPI)

**Technology Stack**:
- Python 3.11
- FastAPI
- Pydantic for validation
- httpx for async HTTP requests
- boto3 for S3 integration

**Architecture Layers**:

1. **API Layer** (`app/api/`):
   - Route handlers
   - Request/response validation
   - Background task management

2. **Service Layer** (`app/services/`):
   - External API integrations
   - Business logic
   - Script generation

3. **Model Layer** (`app/models/`):
   - Pydantic models
   - Data validation
   - Type definitions

4. **Core Layer** (`app/core/`):
   - Configuration management
   - Environment variables
   - Shared utilities

**Key Services**:

1. **ScriptGenerator**:
   - Generates personalized scripts
   - Character-specific templates
   - Dynamic content insertion

2. **ElevenLabsService**:
   - Text-to-speech conversion
   - Voice selection
   - Audio file generation

3. **HeyGenService**:
   - Avatar video generation
   - Lip-sync with audio
   - Video polling and retrieval

4. **StorageService**:
   - S3 upload/download
   - URL generation
   - Optional (fallback supported)

## Data Flow

### Video Generation Pipeline

```
1. User Input
   ↓
2. Form Validation (Frontend)
   ↓
3. POST /api/generate-video
   ↓
4. Create Job ID
   ↓
5. Background Task Start
   │
   ├─▶ Generate Script (ScriptGenerator)
   │   ↓
   ├─▶ Generate Audio (ElevenLabs)
   │   ↓ (30-60s)
   ├─▶ Upload Audio (S3)
   │   ↓
   ├─▶ Generate Video (HeyGen)
   │   ↓ (60-90s)
   └─▶ Update Job Status
   ↓
6. Frontend Polls GET /api/video-status/{job_id}
   ↓
7. Return Video URL
   ↓
8. User Downloads/Views Video
```

### Status Polling

```
Frontend          Backend          HeyGen
   │                 │                │
   ├─── Poll ───────▶│                │
   │                 ├─── Status ────▶│
   │                 │◀─── Response ──┤
   │◀─── Update ─────┤                │
   │                 │                │
   (Wait 2s)         │                │
   │                 │                │
   ├─── Poll ───────▶│                │
   │                 ├─── Status ────▶│
   │                 │◀─── Response ──┤
   │◀─── Update ─────┤                │
```

## API Design

### RESTful Endpoints

**POST /api/generate-video**
- Initiates video generation
- Returns job_id immediately
- Processes in background

**GET /api/video-status/{job_id}**
- Returns current status
- Includes progress percentage
- Returns video URL when complete

**GET /api/health**
- Health check endpoint
- Returns service status

### Response Formats

All responses follow consistent structure:

```json
{
  "job_id": "uuid",
  "status": "pending|processing|done|error",
  "video_url": "optional",
  "error": "optional",
  "progress": 0-100
}
```

## Data Models

### VideoRequest
```python
{
  character: "santa" | "wisemen"
  name: str (1-50 chars)
  age: int (1-18)
  achievement: str (1-200 chars)
  wish: str (1-200 chars)
  tone: "warm" | "cheerful" | "gentle"
  message: Optional[str] (max 500 chars)
}
```

### Job Storage
```python
{
  job_id: str
  status: VideoStatus
  progress: int
  request: VideoRequest
  script: Optional[str]
  audio_url: Optional[str]
  video_url: Optional[str]
  heygen_job_id: Optional[str]
  error: Optional[str]
  created_at: float
}
```

## External API Integration

### ElevenLabs API

**Endpoint**: `POST /v1/text-to-speech/{voice_id}`

**Configuration**:
- Model: `eleven_multilingual_v2`
- Stability: 0.5
- Similarity boost: 0.75
- Style: 0.5
- Speaker boost: True

**Response**: Audio bytes (MP3)

### HeyGen API

**Endpoint**: `POST /v2/video/generate`

**Configuration**:
- Dimension: 1920x1080
- Aspect ratio: 16:9
- Character type: avatar
- Voice type: audio (from ElevenLabs)

**Polling**: `GET /v2/video/{video_id}`

## Storage Strategy

### S3 Storage (Optional)

**Structure**:
```
magicmessage-videos/
├── audio/
│   └── {job_id}.mp3
└── videos/
    └── {job_id}.mp4
```

**Fallback**:
- If S3 not configured, uses HeyGen URLs directly
- Temporary storage for audio
- Videos expire based on HeyGen retention

## Security

### Input Validation

1. **Frontend**: Client-side validation
2. **Backend**: Pydantic models enforce constraints
3. **Sanitization**: Text inputs are stripped and length-limited

### API Keys

- Stored in environment variables
- Never exposed to frontend
- Backend-only access to external APIs

### CORS

- Configured for specific domains
- Production: Vercel domain only
- Development: localhost:3000

## Performance Optimization

### Current Implementation

1. **Background Processing**: FastAPI background tasks
2. **Async Operations**: All external API calls are async
3. **Polling Interval**: 2 seconds (configurable)
4. **Timeout**: 120 seconds max wait

### Future Optimizations

1. **Caching**:
   - Cache generated scripts for similar requests
   - CDN for static assets

2. **Queue System**:
   - Redis-based job queue
   - Separate worker processes

3. **Database**:
   - PostgreSQL for job persistence
   - Query optimization

4. **CDN**:
   - CloudFlare for video delivery
   - Reduced S3 egress costs

## Error Handling

### Backend Errors

1. **API Failures**:
   - Retry logic with exponential backoff
   - Graceful degradation
   - Clear error messages

2. **Validation Errors**:
   - Pydantic validation
   - 422 Unprocessable Entity responses
   - Detailed error descriptions

3. **Timeout Errors**:
   - Maximum wait times enforced
   - Job marked as error after timeout

### Frontend Errors

1. **Network Errors**:
   - Retry mechanism
   - User-friendly error messages
   - Option to restart process

2. **Display Errors**:
   - Error component with reset button
   - Logging for debugging

## Monitoring and Logging

### Backend Logging

- Request/response logging
- Error tracking
- Performance metrics
- API call logging

### Frontend Logging

- Console errors
- API call failures
- User actions tracking

## Scalability

### Current Limits

- **Concurrent Users**: < 10
- **Video Generation**: Sequential per user
- **Storage**: In-memory job tracking

### Scaling Plan

1. **Horizontal Scaling** (10-100 users):
   - Multiple backend instances
   - Redis for job storage
   - Load balancer

2. **Advanced Scaling** (100+ users):
   - Dedicated worker processes
   - PostgreSQL database
   - CDN for video delivery
   - Queue prioritization

## Technology Choices

### Why Next.js?

- Server-side rendering for SEO
- Built-in optimizations
- Easy Vercel deployment
- Great developer experience

### Why FastAPI?

- Async support out of the box
- Automatic API documentation
- Pydantic validation
- High performance

### Why Railway?

- Easy Docker deployment
- Auto-scaling support
- Competitive pricing
- Simple environment management

### Why S3?

- Reliable storage
- Global CDN integration
- Cost-effective
- Industry standard

## Future Enhancements

1. **Multi-language Support**:
   - English, French, German
   - Language detection
   - Localized scripts

2. **Advanced Personalization**:
   - Multiple achievements
   - Photos/images in video
   - Custom background music

3. **Social Features**:
   - Share videos privately
   - QR code generation
   - Email delivery

4. **Analytics**:
   - Usage statistics
   - Popular characters
   - Generation times
   - Error rates

5. **Admin Dashboard**:
   - Job monitoring
   - API usage tracking
   - Cost analysis
