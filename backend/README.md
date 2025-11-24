# MagicMessage Backend

FastAPI backend for AI-powered personalized Christmas videos.

## Setup

See **[Complete Setup Guide](SETUP_GUIDE.md)** or **[Quick Start](QUICK_START.md)** for configuration.

## Quick Run

```bash
# Install
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure .env with API keys (see SETUP_GUIDE.md)

# Run
make run
```

## Testing

```bash
make test    # 52 tests
make lint    # Pylint 10.00/10
```

## Documentation

- [Complete Setup Guide](SETUP_GUIDE.md) - Supabase, Resend, webhooks
- [Quick Start](QUICK_START.md) - 10-minute setup
- [Smee Setup](SMEE_SETUP.md) - Local webhook development
- [API Docs](http://localhost:8000/docs) - Auto-generated (when running)

See **[main README](../README.md)** for project overview.
