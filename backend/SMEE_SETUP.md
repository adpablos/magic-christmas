# Smee.io Setup for HeyGen Webhooks

This guide walks you through setting up Smee.io for local webhook development, following HeyGen's official recommendation.

## Why Smee.io?

**Recommended by HeyGen** because:
- ✅ **Persistent URL** - Same URL every time, no need to re-register webhook
- ✅ **Free forever** - No paid tier needed
- ✅ **Simple** - Just one command to run
- ✅ **No account needed** - Works immediately

## Step-by-Step Setup

### 1. Install Smee Client

```bash
npm install -g smee-client
```

Verify installation:
```bash
smee --version
```

### 2. Create Your Smee Channel

1. Open your browser and go to: **https://smee.io**
2. Click the big blue button: **"Start a new channel"**
3. You'll be redirected to a page with your unique webhook URL

**Example URL:**
```
https://smee.io/abc123xyz789def
```

**⚠️ IMPORTANT:** Save this URL! You'll use it for:
- Starting the Smee proxy
- Registering with HeyGen
- Future development sessions

### 3. Start the Smee Proxy

Open a **new terminal** (keep it running) and run:

```bash
smee --url https://smee.io/YOUR-CHANNEL-ID --path /api/webhook/heygen --port 8000
```

Replace `YOUR-CHANNEL-ID` with your actual Smee URL from step 2.

**Example:**
```bash
smee --url https://smee.io/abc123xyz789def --path /api/webhook/heygen --port 8000
```

You should see:
```
Forwarding https://smee.io/abc123xyz789def to http://127.0.0.1:8000/api/webhook/heygen
Connected https://smee.io/abc123xyz789def
```

**Keep this terminal running!** It acts as a tunnel between Smee.io and your local backend.

### 4. Register Webhook with HeyGen

In a **new terminal**, register your Smee URL with HeyGen:

```bash
cd backend
source venv/bin/activate  # Activate virtual environment
python scripts/register_heygen_webhook.py --url https://smee.io/YOUR-CHANNEL-ID/api/webhook/heygen
```

**Note:** Add `/api/webhook/heygen` to the end of your Smee URL!

**Example:**
```bash
python scripts/register_heygen_webhook.py --url https://smee.io/abc123xyz789def/api/webhook/heygen
```

You should see:
```
✓ Webhook registered successfully!

  Webhook ID: whk_xxxxxxxxxxxxx
  URL: https://smee.io/abc123xyz789def/api/webhook/heygen
  Events: avatar_video.success, avatar_video.fail

  ⚠️  IMPORTANT: Save this secret!
  Webhook Secret: whs_xxxxxxxxxxxxx

  Add this to your .env file:
  HEYGEN_WEBHOOK_SECRET=whs_xxxxxxxxxxxxx
```

### 5. Update .env File

Copy the webhook secret and add it to your `.env` file:

```bash
# In backend/.env
HEYGEN_WEBHOOK_SECRET=whs_xxxxxxxxxxxxx
```

## Testing Your Setup

### 1. Make sure all services are running:

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
make run
# or: uvicorn app.main:app --reload
```

**Terminal 2 - Smee Proxy:**
```bash
smee --url https://smee.io/YOUR-CHANNEL-ID --path /api/webhook/heygen --port 8000
```

**Terminal 3 - Frontend:**
```bash
cd frontend
npm run dev
```

### 2. Generate a test video:

1. Open http://localhost:3000
2. Fill out the form with test data
3. Use your email: `adpabloslopez@gmail.com` (your Resend account email)
4. Submit the form

### 3. Watch the logs:

**In Backend Terminal:**
- You should see the video generation starting
- Job created in Supabase
- Confirmation email sent

**In Smee Terminal:**
- After 5-10 minutes, you'll see the webhook call from HeyGen
- The proxy forwards it to your local backend

**In Browser:**
- Check your email for confirmation
- Wait for completion email with video link

## Troubleshooting

### "Connection refused" error

**Problem:** Smee can't connect to your backend.

**Solution:**
1. Make sure your backend is running on port 8000
2. Check that you're using `--port 8000` in the smee command
3. Verify the path is correct: `--path /api/webhook/heygen`

### "Invalid signature" error

**Problem:** Webhook signature verification failing.

**Solution:**
1. Check that `HEYGEN_WEBHOOK_SECRET` in `.env` matches what HeyGen gave you
2. Make sure you restarted the backend after adding the secret
3. Verify you registered the webhook correctly

### Not receiving webhooks

**Problem:** No webhook calls appearing in Smee terminal.

**Solutions:**
1. **Check Smee is running:** The proxy must be active
2. **Verify webhook registration:**
   ```bash
   python scripts/register_heygen_webhook.py --list
   ```
3. **Check the URL:** Make sure it's registered as `https://smee.io/YOUR-ID/api/webhook/heygen`
4. **Wait longer:** Videos take 5-10 minutes to generate

### Smee URL changed

**Problem:** You lost your Smee URL.

**Solution:**
- If you didn't save it: Create a new channel at https://smee.io
- Re-register the new webhook with HeyGen
- Update the webhook secret in `.env`

**Pro tip:** Bookmark your Smee channel page!

## Daily Workflow

Once set up, your daily workflow is simple:

```bash
# Terminal 1: Start backend
cd backend && source venv/bin/activate && make run

# Terminal 2: Start Smee (use your saved URL)
smee --url https://smee.io/YOUR-CHANNEL-ID --path /api/webhook/heygen --port 8000

# Terminal 3: Start frontend
cd frontend && npm run dev

# Ready to develop! 🚀
```

## Managing Webhooks

### List all registered webhooks:
```bash
python scripts/register_heygen_webhook.py --list
```

### Delete a webhook:
```bash
python scripts/register_heygen_webhook.py --delete WEBHOOK_ID
```

### Re-register (if needed):
```bash
python scripts/register_heygen_webhook.py --url https://smee.io/YOUR-CHANNEL-ID/api/webhook/heygen
```

## Production Deployment

For production, **don't use Smee.io**. Instead:

1. Deploy your backend to a hosting service (Railway, Render, Vercel, etc.)
2. Use your production URL directly:
   ```bash
   python scripts/register_heygen_webhook.py --url https://your-domain.com/api/webhook/heygen
   ```

Smee.io is **only for local development**.

## Need Help?

- **Smee.io docs:** https://smee.io
- **HeyGen webhook docs:** https://docs.heygen.com/docs/using-heygens-webhook-events
- **Project issues:** https://github.com/adpablos/magic-christmas/issues

Happy developing! 🎄✨
