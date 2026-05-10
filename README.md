# Ultimatix Reimagined - Minimal POC

Minimal employee portal demo with a working Smart Fill flow, FastAPI backend, React frontend, MongoDB Atlas storage, and Groq-based LLM calls.

## What this demo includes

- No login and no auth
- Smart Fill button on the timesheet page
- Audit log for every AI-assisted action
- Simple manager audit dashboard
- Dark UI throughout

## Tech Stack

- Frontend: React
- Backend: FastAPI
- Database: MongoDB Atlas
- LLM: Groq API for now

## Project Structure

- backend/main.py
- backend/.env
- backend/requirements.txt
- frontend/package.json
- frontend/public/index.html
- frontend/src/App.jsx
- frontend/src/pages/TimesheetPage.jsx
- frontend/src/pages/AuditPage.jsx
- frontend/src/index.css

## Environment Variables

Set these in [backend/.env](backend/.env):

```env
MONGODB_URI=your_mongodb_atlas_connection_string
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_API_KEY=your_groq_api_key
LLM_MODEL=llama-3.1-8b-instant
```

The Ollama variables are kept commented out in the backend for easy rollback later.

## MongoDB Atlas Setup

- Database name: `ultimatix`
- Collections used:
  - `employees` - seeded automatically with one dummy employee on startup
  - `audit_log` - stores every smart-fill result
  - `timesheets` - stores submitted timesheets

## How To Run

### 1. Install backend dependencies

From the repo root:

```powershell
cd backend
pip install -r requirements.txt
```

### 2. Start the backend

From the repo root:

```powershell
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Install frontend dependencies

From the repo root:

```powershell
cd frontend
npm install
```

### 4. Start the frontend

From the repo root:

```powershell
cd frontend
npm start
```

If you want to start the frontend from the repo root without changing folders, this also works:

```powershell
npm --prefix frontend start
```

### 5. Open the app

- Open http://localhost:3000
- Click `Smart Fill` on the timesheet page
- After the fields animate in, click `Confirm & Submit`

## Local Setup Notes

1. Make sure your Atlas IP allowlist allows this machine.
2. Make sure the MongoDB username and password in `MONGODB_URI` are valid and URL-encoded if needed.
3. Make sure `LLM_API_KEY` is set before using Smart Fill.
4. If MongoDB auth is not ready yet, the backend falls back to in-memory demo mode so the app can still start.

## Expected Behavior

- Timesheet starts empty
- `Repeat Last Week` fills hardcoded data instantly
- `Smart Fill` calls the backend, which calls Groq, then fills fields one by one
- `Confirm & Submit` saves the form to MongoDB and returns a reference like `TS-2026-001`
- `Audit Log` shows the last 10 AI actions and refreshes automatically

## Notes

- No external AI API other than Groq is used right now.
- This is a minimal demo, not production hardened.
