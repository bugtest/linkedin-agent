# LinkedIn Networking Agent

AI-driven LinkedIn outreach that sends personalized connection requests, follow-ups, and engages with prospects — mirroring your voice.

## Setup

1. `python -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. `playwright install chromium`
4. Copy `.env.example` to `.env` and fill in your API keys
5. Export LinkedIn session cookies to `data/cookies.json` (see below)
6. `python -m agent.main`

## Exporting LinkedIn Cookies

1. Open LinkedIn in Chrome/Firefox
2. Open DevTools → Application → Cookies
3. Copy `li_at` and `session_id` values
4. Create `data/cookies.json`:
```json
[
  {"name": "li_at", "value": "your-li_at-value", "domain": ".linkedin.com"},
  {"name": "session_id", "value": "your-session-id", "domain": ".linkedin.com"}
]
```

## Cookie Refresh

LinkedIn session cookies expire every ~2-4 weeks. Re-export fresh cookies and replace `data/cookies.json` before running the agent. The agent will warn if cookies appear stale.

## Dashboard

Access at `http://localhost:5000` after starting the agent.

## Project Structure

- `agent/` — core modules
- `templates/` — outreach message templates (YAML)
- `data/` — SQLite DB and cookies
- `outputs/` — research module CSV exports