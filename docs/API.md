# MagicMessage API Reference

Complete API documentation for the MagicMessage backend.

## Base URL

- **Development**: `http://localhost:8000`
- **Production**: `https://your-backend-url.railway.app`

## Authentication

Currently, no authentication is required. Future versions may implement API key authentication.

## Endpoints

### Health Check

Check if the API is running and healthy.

**Endpoint**: `GET /api/health`

**Response**:
```json
{
  "status": "healthy",
  "service": "magicmessage-api",
  "version": "1.0.0"
}
```

**Status Codes**:
- `200 OK`: Service is healthy

---

### Generate Video

Initiate the video generation process.

**Endpoint**: `POST /api/generate-video`

**Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
  "character": "santa",
  "name": "María",
  "age": 7,
  "achievement": "learned to ride a bike without training wheels",
  "wish": "wants a dollhouse with furniture",
  "tone": "warm",
  "message": "She has been very helpful with her little brother this year"
}
```

**Parameters**:

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-------------|-------------|
| character | string | Yes | "santa" or "wisemen" | Character for the video |
| name | string | Yes | 1-50 characters | Child's name |
| age | integer | Yes | 1-18 | Child's age |
| achievement | string | Yes | 1-200 characters | Recent achievement |
| wish | string | Yes | 1-200 characters | Christmas wish |
| tone | string | No | "warm", "cheerful", or "gentle" | Message tone (default: "warm") |
| message | string | No | max 500 characters | Optional message from parents |

**Response**:
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "message": "Video generation started successfully"
}
```

**Status Codes**:
- `200 OK`: Request accepted, processing started
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error

**Example Request**:
```bash
curl -X POST "http://localhost:8000/api/generate-video" \
  -H "Content-Type: application/json" \
  -d '{
    "character": "santa",
    "name": "María",
    "age": 7,
    "achievement": "learned to ride a bike",
    "wish": "wants a dollhouse",
    "tone": "warm"
  }'
```

**Error Response**:
```json
{
  "detail": [
    {
      "loc": ["body", "age"],
      "msg": "ensure this value is less than or equal to 18",
      "type": "value_error.number.not_le"
    }
  ]
}
```

---

### Get Video Status

Check the status of a video generation job.

**Endpoint**: `GET /api/video-status/{job_id}`

**Parameters**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| job_id | string (path) | Yes | Job identifier from generate-video response |

**Response** (Pending/Processing):
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "video_url": null,
  "error": null,
  "progress": 45
}
```

**Response** (Done):
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "done",
  "video_url": "https://example.com/video.mp4",
  "error": null,
  "progress": 100
}
```

**Response** (Error):
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "error",
  "video_url": null,
  "error": "Video generation timeout or failed",
  "progress": 70
}
```

**Status Codes**:
- `200 OK`: Status retrieved successfully
- `404 Not Found`: Job ID not found

**Example Request**:
```bash
curl "http://localhost:8000/api/video-status/550e8400-e29b-41d4-a716-446655440000"
```

---

## Data Models

### Character

Valid character types:

```typescript
type Character = "santa" | "wisemen"
```

### Tone

Valid tone types:

```typescript
type Tone = "warm" | "cheerful" | "gentle"
```

### VideoStatus

Valid status values:

```typescript
type VideoStatus = "pending" | "processing" | "done" | "error"
```

### VideoRequest

Complete request model:

```typescript
interface VideoRequest {
  character: Character;
  name: string;           // 1-50 chars
  age: number;            // 1-18
  achievement: string;    // 1-200 chars
  wish: string;           // 1-200 chars
  tone: Tone;            // optional, default: "warm"
  message?: string;       // optional, max 500 chars
}
```

### VideoResponse

Initial response from generate-video:

```typescript
interface VideoResponse {
  job_id: string;
  status: VideoStatus;
  message: string;
}
```

### VideoStatusResponse

Status check response:

```typescript
interface VideoStatusResponse {
  job_id: string;
  status: VideoStatus;
  video_url?: string;
  error?: string;
  progress?: number;      // 0-100
}
```

## Status Progression

Typical status progression for a successful video:

1. **pending** (0-10%): Job created, waiting to start
2. **processing** (10-30%): Script generation
3. **processing** (30-60%): Audio generation (ElevenLabs)
4. **processing** (60-70%): Audio upload
5. **processing** (70-100%): Video generation (HeyGen)
6. **done** (100%): Video ready, URL available

## Error Handling

### Client Errors (4xx)

**404 Not Found**:
```json
{
  "detail": "Job not found"
}
```

**422 Unprocessable Entity**:
```json
{
  "detail": [
    {
      "loc": ["body", "field_name"],
      "msg": "error message",
      "type": "error_type"
    }
  ]
}
```

### Server Errors (5xx)

**500 Internal Server Error**:
```json
{
  "detail": "Internal server error"
}
```

## Rate Limiting

Currently no rate limiting is implemented. For production use, consider implementing:

- 10 requests per minute per IP
- 50 video generations per day per IP

## CORS

The API supports CORS for configured origins:

- Development: `http://localhost:3000`
- Production: Your Vercel domain

Allowed methods: `GET`, `POST`, `OPTIONS`
Allowed headers: All

## Webhooks

Future implementation may include webhooks for job completion:

```json
POST {webhook_url}
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "done",
  "video_url": "https://example.com/video.mp4"
}
```

## Polling Best Practices

When polling for video status:

1. **Interval**: Poll every 2 seconds
2. **Timeout**: Stop after 120 seconds (60 attempts)
3. **Exponential Backoff**: Consider implementing for production
4. **Error Handling**: Handle network errors gracefully

**Example Polling Implementation**:

```javascript
async function pollVideoStatus(jobId, maxAttempts = 60) {
  let attempts = 0;

  while (attempts < maxAttempts) {
    const response = await fetch(`/api/video-status/${jobId}`);
    const data = await response.json();

    if (data.status === 'done' || data.status === 'error') {
      return data;
    }

    await new Promise(resolve => setTimeout(resolve, 2000));
    attempts++;
  }

  throw new Error('Timeout waiting for video');
}
```

## Video URLs

Video URLs returned by the API:

- **Format**: MP4
- **Resolution**: 1920x1080 (1080p)
- **Duration**: 60-90 seconds
- **Expiration**: Depends on storage provider (HeyGen or S3)

## API Limits

### Request Limits

- **Max request body size**: 10KB
- **Max string lengths**: See field constraints above

### Processing Limits

- **Max video duration**: 90 seconds
- **Max concurrent jobs**: 10 (current infrastructure)
- **Job retention**: In-memory (cleared on restart)

## Testing

### Test Endpoint

Use the health endpoint for uptime monitoring:

```bash
curl http://localhost:8000/api/health
```

### Test Video Generation

Minimal test request:

```bash
curl -X POST "http://localhost:8000/api/generate-video" \
  -H "Content-Type: application/json" \
  -d '{
    "character": "santa",
    "name": "Test",
    "age": 5,
    "achievement": "being awesome",
    "wish": "wants a test gift"
  }'
```

## OpenAPI Documentation

Interactive API documentation is available at:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

These provide:
- Interactive API testing
- Complete schema documentation
- Example requests and responses
- Try-it-out functionality

## SDK / Client Libraries

### JavaScript/TypeScript

See `frontend/lib/api.ts` for a ready-to-use client implementation.

### Python

```python
import httpx

class MagicMessageClient:
    def __init__(self, base_url: str):
        self.base_url = base_url

    async def generate_video(self, request: dict) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/generate-video",
                json=request
            )
            return response.json()

    async def get_status(self, job_id: str) -> dict:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/video-status/{job_id}"
            )
            return response.json()
```

## Support

For API issues:

1. Check this documentation
2. Review OpenAPI docs at `/docs`
3. Check server logs
4. Verify API keys are configured correctly
5. Test with minimal example request
