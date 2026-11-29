# Portfolio - Full Stack (React + FastAPI)

**Live Demo:** https://seriouslyanuj.github.io/portfolio/

## Project Structure

```
portfolio/
├── frontend/   # React + Vite + TypeScript + Tailwind
└── backend/    # FastAPI + Python
```

## Quick Start

```bash
# Terminal 1 - Start FastAPI
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8080

# Terminal 2 - Start React (from the repository root)
cd frontend
npm install
npm run dev
```

- Frontend: http://localhost:3000
- Backend: http://localhost:8080
- Health: http://localhost:8080/api/health

See `frontend/README.md` and `backend/README.md` for setup and deployment
instructions. Deploy the backend as an ASGI web service, then set the GitHub
repository Actions variable `VITE_API_BASE_URL` to its public URL. Set the
backend's `ALLOWED_ORIGINS` to `https://seriouslyanuj.github.io`.
