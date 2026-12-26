# Portfolio - Full Stack (React + FastAPI)

**Live Demo:** https://seriouslyanuj.github.io/

The frontend is hosted on GitHub Pages. Contact form submissions are delivered by Web3Forms, so the FastAPI backend is not required to run the live website. The backend remains available for future integrations.

## Project Structure

```
portfolio/
├── frontend/  # React + Vite + TypeScript + Tailwind
└── backend/   # Optional FastAPI + Python service
```

## Quick Start

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Copy `frontend/.env.example` to `frontend/.env` and set `VITE_WEB3FORMS_ACCESS_KEY` to enable contact submissions during local development. For GitHub Pages deployments, set the same repository Actions variable.

### Optional FastAPI backend

From the repository root, in a separate Windows PowerShell terminal:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8080
```

- Frontend: http://localhost:3000
- Backend: http://localhost:8080
- Health: http://localhost:8080/api/health

See `frontend/README.md` for contact form and Pages setup. See `backend/README.md` for the optional ASGI service and its configuration.
