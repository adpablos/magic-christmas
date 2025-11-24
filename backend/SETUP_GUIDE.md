# MagicMessage Setup Guide

This guide will help you set up Supabase and Resend for the webhook-based video generation system.

## 📋 Quick Checklist

- [ ] Supabase account created
- [ ] Database table created
- [ ] Supabase credentials added to `.env`
- [ ] Supabase connection tested
- [ ] Resend account created
- [ ] Domain configured or using test email
- [ ] Resend API key added to `.env`
- [ ] Resend emails tested
- [ ] HeyGen webhook registered (for production)

---

## 🗄️ Supabase Setup (5 minutes)

### 1. Create Account & Project

1. Go to https://supabase.com
2. Sign up with GitHub or email
3. Create new project:
   - Name: `magicmessage`
   - Database Password: (generate and save!)
   - Region: Choose closest to your users
   - Click "Create new project" (wait 2-3 minutes)

### 2. Create Database Table

1. Click **SQL Editor** in left sidebar
2. Click **New query**
3. Paste and run this SQL:

```sql
-- Create video_jobs table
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

-- Create indexes
CREATE INDEX idx_video_jobs_email ON video_jobs(email);
CREATE INDEX idx_video_jobs_status ON video_jobs(status);
CREATE INDEX idx_video_jobs_created_at ON video_jobs(created_at DESC);
CREATE INDEX idx_video_jobs_expires_at ON video_jobs(expires_at);
```

4. Click **Run** (or Ctrl/Cmd + Enter)
5. Verify: Click **Table Editor** → should see `video_jobs` table

### 3. Get API Credentials

1. Click **Settings** → **API**
2. Copy these values:
   - **Project URL**: `https://xxxxx.supabase.co`
   - **anon/public key**: Long string starting with `eyJ...`

3. Update `.env`:

```bash
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.your-key-here
```

### 4. Test Connection

```bash
cd backend
python scripts/test_supabase.py
```

**Expected output:**
```
✅ All Supabase tests passed!
Your Supabase is configured correctly! 🎉
```

---

## 📧 Resend Setup (5 minutes)

### 1. Create Account

1. Go to https://resend.com
2. Sign up with email or GitHub
3. Verify your email (check inbox)

### 2. Configure Email

**For Development (Easy):**
- Use `onboarding@resend.dev` (already verified)
- Can only send to your registered email
- Perfect for testing!

**For Production (Custom Domain):**
1. Click **Domains** → **Add Domain**
2. Enter your domain (e.g., `magicmessage.com`)
3. Add DNS records shown (at your domain provider):
   - TXT record for verification
   - MX records for receiving
   - CNAME for sending
4. Wait 5-10 minutes, click **Verify**

### 3. Get API Key

1. Click **API Keys** → **Create API Key**
2. Name: `MagicMessage Backend`
3. Permission: **Full Access** (or "Sending access")
4. **Copy the key immediately!** (Can't see it again)

### 4. Update `.env`

**Development:**
```bash
RESEND_API_KEY=re_your_key_here
RESEND_FROM_EMAIL=MagicMessage <onboarding@resend.dev>
```

**Production:**
```bash
RESEND_API_KEY=re_your_key_here
RESEND_FROM_EMAIL=MagicMessage <noreply@magicmessage.com>
```

### 5. Test Emails

```bash
cd backend
python scripts/test_resend.py your-email@example.com
```

**Note:** If using `onboarding@resend.dev`, use the same email registered with Resend.

**Expected output:**
```
✅ All email tests passed!
📬 Check your inbox at your-email@example.com
   You should receive 3 test emails!
```

**Check your inbox for:**
- ✨ Magic is Happening! (Confirmation email)
- 🎄 Your Video is Ready! (Completion email)
- ⚠️ We Hit a Snag (Failure email)

---

## 🔗 HeyGen Webhook Setup

### For Local Development (Smee.io - Recommended by HeyGen)

**Why Smee.io?** HeyGen recommends Smee.io because it provides a persistent URL that doesn't change between sessions, unlike ngrok's free tier.

**📖 Detailed Guide:** See [SMEE_SETUP.md](./SMEE_SETUP.md) for complete instructions with screenshots and troubleshooting.

**Quick Setup:**

1. **Install Smee client:**
   ```bash
   npm install -g smee-client
   ```

2. **Create a Smee channel:**
   - Go to https://smee.io
   - Click "Start a new channel"
   - Copy your webhook URL (e.g., `https://smee.io/abc123xyz`)
   - **Save this URL** - it's permanent and reusable!

3. **Start Smee proxy** (in a separate terminal):
   ```bash
   smee --url https://smee.io/YOUR-CHANNEL-ID --path /api/webhook/heygen --port 8000
   ```

   Keep this running while developing. It forwards webhook calls to your local backend.

4. **Register webhook with HeyGen:**
   ```bash
   cd backend
   python scripts/register_heygen_webhook.py --url https://smee.io/YOUR-CHANNEL-ID/api/webhook/heygen
   ```

5. **Copy the webhook secret to `.env`:**
   ```bash
   HEYGEN_WEBHOOK_SECRET=the_secret_shown_in_output
   ```

### Alternative: Local Development with ngrok

If you prefer ngrok:

1. **Install ngrok:**
   ```bash
   brew install ngrok
   ```

2. **Start ngrok:**
   ```bash
   ngrok http 8000
   ```

   Note: URL changes each restart on free tier

3. **Register webhook:**
   ```bash
   python scripts/register_heygen_webhook.py --url https://abc123.ngrok.io/api/webhook/heygen
   ```

### For Production

1. **Deploy your backend** (Railway, Render, etc.)

2. **Register webhook with production URL:**
   ```bash
   python scripts/register_heygen_webhook.py --url https://your-production-domain.com/api/webhook/heygen
   ```

3. **Update `.env` with webhook secret**

### Manage Webhooks

```bash
# List all registered webhooks
python scripts/register_heygen_webhook.py --list

# Delete a webhook
python scripts/register_heygen_webhook.py --delete WEBHOOK_ID
```

---

## 🧪 Testing the Complete Flow

Once everything is set up:

1. **Start backend:**
   ```bash
   cd backend
   make run
   # or: uvicorn app.main:app --reload
   ```

2. **Start frontend:**
   ```bash
   cd frontend
   npm run dev
   ```

3. **Start ngrok (if local):**
   ```bash
   ngrok http 8000
   ```

4. **Submit a video request** through the UI

5. **Check logs:**
   - Backend should show job creation
   - Should see confirmation email sent
   - HeyGen video creation started

6. **Wait for webhook:**
   - HeyGen will call your webhook when done (5-10 min)
   - Backend processes webhook
   - Completion email sent
   - Video viewable at `/video/{job_id}`

---

## 📊 Monitoring

### View Supabase Data

1. Go to Supabase dashboard
2. Click **Table Editor** → `video_jobs`
3. See all jobs with status

### View Resend Emails

1. Go to Resend dashboard
2. Click **Emails** to see all sent emails
3. View delivery status, opens, clicks

### View HeyGen Webhooks

1. Go to HeyGen dashboard
2. Check webhook delivery logs
3. See success/failure rates

---

## 🚨 Troubleshooting

### Supabase Issues

**"relation 'video_jobs' does not exist"**
- Run the SQL table creation script again
- Make sure you're in the correct project

**"Invalid API key"**
- Double-check `SUPABASE_KEY` in `.env`
- Use the **anon/public** key, not the service role key

### Resend Issues

**"Invalid API key"**
- Verify `RESEND_API_KEY` in `.env`
- Regenerate key if needed

**"Email not verified"**
- If using custom domain, verify DNS records are correct
- Use `onboarding@resend.dev` for testing

**"Email not delivered"**
- Check Resend dashboard for bounce/error logs
- Verify recipient email is valid
- If using `onboarding@resend.dev`, must send to your registered email

### Webhook Issues

**Webhook not receiving calls:**
- Ensure ngrok is running (for local)
- Check HeyGen webhook registration: `python scripts/register_heygen_webhook.py --list`
- Verify URL is publicly accessible

**"Invalid signature"**
- Check `HEYGEN_WEBHOOK_SECRET` in `.env` matches registered webhook
- Re-register webhook if needed

---

## 📝 Environment Variables Summary

Here's your complete `.env` file:

```bash
# OpenAI
OPENAI_API_KEY=sk-proj-...

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Resend
RESEND_API_KEY=re_...
RESEND_FROM_EMAIL=MagicMessage <onboarding@resend.dev>

# HeyGen
HEYGEN_API_KEY=sk_V2_hgu_...
HEYGEN_TALKING_PHOTO_ID_SANTA=acc8d293ca344dbfafd5ccbd400a5586
HEYGEN_TALKING_PHOTO_ID_WISEMAN=your_wiseman_avatar_id
HEYGEN_WEBHOOK_SECRET=your_webhook_secret

# ElevenLabs
ELEVENLABS_API_KEY=6fbdee3ce1732417...
ELEVENLABS_VOICE_ID_SANTA=MDLAMJ0jxkpYkjXbmG4t
ELEVENLABS_VOICE_ID_WISEMAN=JGBdjWWNG7dJzP6zZ2F7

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

---

## ✅ Next Steps

Once setup is complete:

1. Test the complete flow with a real video request
2. Update email template URLs with your production domain
3. Configure custom domain for Resend (for production)
4. Set up monitoring/alerts for failed jobs
5. Configure automatic cleanup of expired jobs (Supabase Edge Functions or cron)

---

## 🆘 Need Help?

- **Supabase**: https://supabase.com/docs
- **Resend**: https://resend.com/docs
- **HeyGen**: https://docs.heygen.com
- **Project Issues**: https://github.com/adpablos/magic-christmas/issues

Happy coding! 🎄✨
