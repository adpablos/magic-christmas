# 🚀 Quick Start - Setup in 10 Minutes

## Step 1: Supabase (3 minutes)

```bash
# 1. Create account: https://supabase.com
# 2. Create project (wait 2-3 min)
# 3. In SQL Editor, run this:
```

```sql
CREATE TABLE video_jobs (
  id TEXT PRIMARY KEY,
  email TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
  request_data JSONB NOT NULL,
  video_url TEXT,
  error_message TEXT,
  heygen_video_id TEXT,
  created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
  completed_at TIMESTAMP WITH TIME ZONE,
  expires_at TIMESTAMP WITH TIME ZONE DEFAULT (NOW() + INTERVAL '30 days')
);

CREATE INDEX idx_video_jobs_email ON video_jobs(email);
CREATE INDEX idx_video_jobs_status ON video_jobs(status);
CREATE INDEX idx_video_jobs_created_at ON video_jobs(created_at DESC);
CREATE INDEX idx_video_jobs_expires_at ON video_jobs(expires_at);
```

```bash
# 4. Get credentials from Settings → API
# 5. Add to .env:
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# 6. Test:
python scripts/test_supabase.py
```

## Step 2: Resend (2 minutes)

```bash
# 1. Create account: https://resend.com
# 2. Verify email
# 3. Get API key from API Keys → Create API Key
# 4. Add to .env:
RESEND_API_KEY=re_...
RESEND_FROM_EMAIL=MagicMessage <onboarding@resend.dev>

# 5. Test (use your email):
python scripts/test_resend.py your-email@example.com
```

## Step 3: HeyGen Webhook (5 minutes)

```bash
# For local development (Smee.io - HeyGen's recommendation):

# 1. Install Smee client:
npm install -g smee-client

# 2. Go to https://smee.io → "Start a new channel"
#    Copy your URL (e.g., https://smee.io/abc123xyz)
#    Save it - it's permanent!

# 3. Start Smee proxy (keep running in terminal):
smee --url https://smee.io/YOUR-CHANNEL-ID --path /api/webhook/heygen --port 8000

# 4. Register webhook (new terminal):
python scripts/register_heygen_webhook.py --url https://smee.io/YOUR-CHANNEL-ID/api/webhook/heygen

# 5. Copy webhook secret to .env:
HEYGEN_WEBHOOK_SECRET=the_secret_shown

# Alternative: Use ngrok (URL changes each restart on free tier)
# brew install ngrok && ngrok http 8000
```

## Done! 🎉

Test the complete flow:

```bash
# Terminal 1: Backend
cd backend
make run

# Terminal 2: Frontend
cd frontend
npm run dev

# Terminal 3: Smee proxy (if local)
smee --url https://smee.io/YOUR-CHANNEL-ID --path /api/webhook/heygen --port 8000

# Open http://localhost:3000 and create a video!
```

---

**Full Guide:** See [SETUP_GUIDE.md](./SETUP_GUIDE.md) for detailed instructions and troubleshooting.
