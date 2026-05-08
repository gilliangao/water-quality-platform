# Water Quality Platform

A standalone water quality assessment platform for combined sewer overflow screening, built to demonstrate UK UPM-style process modelling and SOAF-aligned reporting.

## Stack

- `backend/`: FastAPI API for demo and assessment runs
- `frontend/`: React + Vite interface for the home, demo, and run flows

## Local development

Backend:

```bash
cd backend
UV_CACHE_DIR=/private/tmp/uv-cache uv run --with-requirements requirements.txt uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 4173
```

## Verification

- Backend tests: `12 passed`
- Frontend production build: `npm run build`
