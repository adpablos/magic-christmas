# MagicMessage Deployment Guide

Complete guide for deploying MagicMessage to production.

## Overview

- **Frontend**: Vercel
- **Backend**: Railway
- **Storage**: AWS S3 (optional)

## Prerequisites

1. GitHub account with the repository
2. Vercel account
3. Railway account
4. API keys:
   - ElevenLabs API key
   - HeyGen API key
   - AWS credentials (optional)

## Backend Deployment (Railway)

### Step 1: Create Railway Project

1. Go to [Railway](https://railway.app)
2. Click "New Project"
3. Select "Deploy from GitHub repo"
4. Choose your `magic-christmas` repository
5. Select the `backend` directory as the root

### Step 2: Configure Environment Variables

In Railway dashboard, add these environment variables:

```
ELEVENLABS_API_KEY=your_key
ELEVENLABS_VOICE_ID_SANTA=voice_id
ELEVENLABS_VOICE_ID_WISEMAN=voice_id
HEYGEN_API_KEY=your_key
HEYGEN_AVATAR_ID_SANTA=avatar_id
HEYGEN_AVATAR_ID_WISEMAN=avatar_id
AWS_ACCESS_KEY_ID=your_key (optional)
AWS_SECRET_ACCESS_KEY=your_secret (optional)
AWS_BUCKET_NAME=your_bucket (optional)
AWS_REGION=us-east-1
ENVIRONMENT=production
DEBUG=false
CORS_ORIGINS=https://yourdomain.vercel.app
```

### Step 3: Deploy

Railway will automatically:
1. Detect the Dockerfile
2. Build the Docker image
3. Deploy the application
4. Provide a public URL

Save this URL - you'll need it for the frontend.

## Frontend Deployment (Vercel)

### Step 1: Create Vercel Project

1. Go to [Vercel](https://vercel.com)
2. Click "Add New Project"
3. Import your `magic-christmas` repository
4. Set root directory to `frontend`
5. Framework preset will be detected as "Next.js"

### Step 2: Configure Environment Variables

Add this environment variable:

```
NEXT_PUBLIC_API_URL=https://your-railway-url.railway.app
```

### Step 3: Deploy

Click "Deploy" - Vercel will:
1. Install dependencies
2. Build the Next.js application
3. Deploy to edge network
4. Provide a public URL

## AWS S3 Setup (Optional)

If you want to use S3 for video storage:

### Step 1: Create S3 Bucket

1. Go to AWS S3 Console
2. Click "Create bucket"
3. Name: `magicmessage-videos`
4. Region: `us-east-1` (or your preferred region)
5. Uncheck "Block all public access"
6. Create bucket

### Step 2: Configure CORS

Add this CORS configuration to your bucket:

```json
[
  {
    "AllowedHeaders": ["*"],
    "AllowedMethods": ["GET", "PUT", "POST"],
    "AllowedOrigins": ["*"],
    "ExposeHeaders": []
  }
]
```

### Step 3: Create IAM User

1. Go to IAM Console
2. Create new user with programmatic access
3. Attach policy: `AmazonS3FullAccess` (or create custom policy)
4. Save Access Key ID and Secret Access Key
5. Add these to Railway environment variables

## Voice and Avatar Configuration

### ElevenLabs Voice Setup

1. Go to [ElevenLabs](https://elevenlabs.io)
2. Browse or create voices for:
   - Santa Claus (warm, jolly, elderly male)
   - Wise Man (gentle, wise, mature male)
3. Copy voice IDs to environment variables

### HeyGen Avatar Setup

1. Go to [HeyGen](https://heygen.com)
2. Browse or create avatars for:
   - Santa Claus
   - Wise Man
3. Copy avatar IDs to environment variables

## Post-Deployment Checks

1. **Backend Health Check**:
   ```bash
   curl https://your-backend-url/api/health
   ```

2. **Frontend Access**:
   Visit your Vercel URL and test character selection

3. **Full Flow Test**:
   - Select a character
   - Fill in the form
   - Generate a test video
   - Verify video is created and downloadable

## Monitoring

### Railway Monitoring

- Check logs in Railway dashboard
- Monitor resource usage
- Set up alerts for errors

### Vercel Monitoring

- Check deployment logs
- Monitor function execution times
- Review error reports

## Troubleshooting

### Backend Issues

1. **503 Service Unavailable**:
   - Check Railway logs
   - Verify environment variables
   - Check API key validity

2. **CORS Errors**:
   - Verify `CORS_ORIGINS` includes your Vercel URL
   - Check Vercel URL is correct

3. **Video Generation Fails**:
   - Check ElevenLabs API quota
   - Check HeyGen API quota
   - Verify voice and avatar IDs

### Frontend Issues

1. **API Connection Errors**:
   - Verify `NEXT_PUBLIC_API_URL` is correct
   - Check backend is running
   - Test backend health endpoint

2. **Build Failures**:
   - Check Node.js version (18+)
   - Clear Vercel build cache
   - Check for TypeScript errors

## Scaling Considerations

### Current Setup (< 10 concurrent users)

- Railway free tier or basic plan
- Vercel free tier
- In-memory job storage

### Future Scaling (10+ concurrent users)

1. **Job Queue**: Replace in-memory storage with Redis
2. **Database**: Add PostgreSQL for job persistence
3. **CDN**: Use Cloudflare for video delivery
4. **Caching**: Implement response caching
5. **Load Balancing**: Add multiple backend instances

## Security Best Practices

1. **API Keys**: Never commit API keys to repository
2. **CORS**: Restrict to specific domains in production
3. **Rate Limiting**: Implement rate limiting on backend
4. **Input Validation**: All inputs are validated server-side
5. **HTTPS**: Always use HTTPS in production

## Cost Estimates

### Monthly Costs (10 videos/month)

- Railway: $0-5 (depending on usage)
- Vercel: $0 (free tier)
- ElevenLabs: ~$3 (10 videos × $0.30)
- HeyGen: ~$6 (10 videos × $0.60)
- S3: ~$1 (storage + transfer)

**Total**: ~$10-15/month

## Backup and Recovery

1. **Code**: Version controlled in GitHub
2. **Environment Variables**: Document separately (secure location)
3. **Videos**: S3 has built-in redundancy
4. **Database**: Set up automated backups if using PostgreSQL

## Support

For issues:
1. Check logs in Railway/Vercel dashboards
2. Review API documentation for ElevenLabs/HeyGen
3. Test endpoints individually
4. Check this deployment guide for troubleshooting steps
