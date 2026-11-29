# Portfolio Backend

FastAPI service for the portfolio contact form.

## API

| Method | URL | Description |
|--------|-----|-------------|
| `GET` | `/api/health` | Health check |
| `POST` | `/api/contact` | Submit contact form |

`POST /api/contact` expects `name`, `email`, and `message` (plus an optional
honeypot field used by the frontend). It returns
`{ "success": boolean, "message": string }`.

## Run locally

Requires Python 3.10 or later.

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8080
```

The API is available at http://localhost:8080. Run tests with `pytest`.
Backend logs are written to the console. They include request methods, paths,
statuses, durations, validation failures, and contact-delivery outcomes, but
do not include contact message contents or email addresses. Set `LOG_LEVEL`
to adjust verbosity (defaults to `INFO`).

## Deploy

Deploy this directory as a Python web service on a host that supports ASGI:

- Build/install command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Health check path: `/api/health`

Set these environment variables in the hosting provider:

| Variable | Required | Description |
|----------|----------|-------------|
| `ALLOWED_ORIGINS` | Yes for production | Comma-separated browser origins, e.g. `https://seriouslyanuj.github.io` |
| `MAIL_ENABLED` | No | `true` to send contact submissions by SMTP; defaults to `false` |
| `MAIL_RECIPIENT_EMAIL` | When mail is enabled | Email address that receives submissions |
| `SMTP_HOST` | When mail is enabled | SMTP server hostname |
| `SMTP_PORT` | No | SMTP server port; defaults to `587` |
| `SMTP_USERNAME` | Depends on provider | SMTP login username |
| `SMTP_PASSWORD` | Depends on provider | SMTP login password or app password |
| `SMTP_FROM_EMAIL` | No | Sender address; defaults to `SMTP_USERNAME` |

When mail is disabled, the API acknowledges submissions but does not store or
log their contents; it returns `503` so the frontend won't report a false
success. Configure SMTP and set `MAIL_ENABLED=true` for production contact
delivery.

The contact endpoint limits each client to five attempts per minute and
rejects submissions that fill the hidden honeypot field. The in-memory limit
applies per backend process; use host-level rate limiting as well when running
multiple instances, and configure trusted proxy headers so the backend sees
the actual client address.

After deployment, set the GitHub repository Actions variable
`VITE_API_BASE_URL` to the backend's public base URL (without a trailing slash).
The frontend deployment workflow uses it when building the GitHub Pages site.
