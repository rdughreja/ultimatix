# TODO: Setup Guide for GitHub Users

This document walks through all setup steps needed to get the Ultimatix Reimagined POC running locally.

## Prerequisites

- Python 3.9+ (for backend)
- Node.js 16+ (for frontend)
- Git
- A valid Groq API key
- A MongoDB Atlas account with a free cluster

---

## Step 1: Clone & Install Dependencies

```powershell
# Clone the repo
git clone https://github.com/your-org/ultimatix-reimagined.git
cd ultimatix-reimagined

# Backend dependencies
cd backend
pip install -r requirements.txt
cd ..

# Frontend dependencies
cd frontend
npm install
cd ..
```

---

## Step 2: Get Groq API Key

1. Go to [console.groq.com](https://console.groq.com)
2. Sign up (free tier available)
3. Navigate to **API Keys**
4. Create a new API key and copy it

---

## Step 3: Set Up MongoDB Atlas

### 3a. Create a Free Cluster

1. Go to [mongodb.com/cloud/atlas](https://mongodb.com/cloud/atlas)
2. Sign up or log in
3. Click **Create** → **Build a Cluster** → choose **Free Tier (M0)**
4. Name it `ultimatix`
5. Select a region close to you
6. Wait for cluster to deploy (~5 minutes)

### 3b. Create a Database User

1. In Atlas, go to **Database Access**
2. Click **Add New Database User**
3. Choose **Username/Password** authentication
4. Set username: `rushi` (or any name; update .env accordingly)
5. Set a strong password (copy it—you'll need it)
6. Click **Add User**

### 3c. Allowlist Your IP

1. In Atlas, go to **Network Access**
2. Click **Add IP Address**
3. Click **Add Current IP Address** (or enter `0.0.0.0/0` for any IP in dev only)
4. Click **Confirm**

### 3d. Get Connection String

1. In Atlas, go to **Databases**
2. Click **Connect** on your cluster
3. Choose **Drivers** → **Node.js**
4. Copy the connection string (looks like: `mongodb+srv://rushi:<password>@cluster0.s4q0g.mongodb.net/?appName=Cluster0`)
5. Keep this handy—you'll paste it into `.env`

---

## Step 4: Configure Environment Variables

Edit `backend/.env` and fill in:

```env
# MongoDB Atlas URI - paste from step 3d, replace <password> with actual password
MONGODB_URI=mongodb+srv://rushi:<password>@cluster0.s4q0g.mongodb.net/?appName=Cluster0

# Groq API setup
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_API_KEY=gsk_YOUR_ACTUAL_KEY_HERE
LLM_MODEL=llama-3.1-8b-instant
```

**⚠️ Important:** Replace `<password>` in MONGODB_URI with the actual password you set in step 3b. If your password has special characters like `@` or `#`, URL-encode them:
- `@` → `%40`
- `#` → `%23`
- `:` → `%3A`

Example:
```env
# If your password is: myPass@word123
# Encoded password is: myPass%40word123
MONGODB_URI=mongodb+srv://rushi:myPass%40word123@cluster0.s4q0g.mongodb.net/?appName=Cluster0
```

---

## Step 5: Verify Backend Connection

From the `backend/` directory:

```powershell
cd backend
python -c "from main import *; print('✓ Backend imports OK')"
```

You should see:
```
✓ Backend imports OK
```

If you see a MongoDB connection error, check:
- MONGODB_URI is correct (including URL-encoded password)
- IP is allowlisted in Atlas Network Access
- Password is correct

---

## Step 6: Start the Backend

From repo root:

```powershell
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

---

## Step 7: Start the Frontend

From repo root (in a new terminal):

```powershell
cd frontend
npm start
```

Wait for:
```
webpack compiled successfully
```

Then your browser should open to http://localhost:3000 automatically.

---

## Step 8: Test the Flow

1. Navigate to **Timesheet** page
2. Click **Smart Fill** button
3. Wait for fields to animate and fill with AI-generated timesheet data
4. Click **Confirm & Submit**
5. You should see a success toast: `✅ Timesheet submitted! Ref: TS-2026-001`
6. Go to **Audit Log** page and verify the entry appears

---

## Troubleshooting

### Backend won't start - MongoDB error

**Error:** `pymongo.errors.OperationFailure: bad auth : authentication failed`

**Fix:**
- Verify password in MONGODB_URI is correct and URL-encoded
- Verify IP is allowlisted in Atlas (Network Access → Add IP)
- Wait a few minutes after adding IP (Atlas can take time to sync)
- Restart the backend

### Groq API error

**Error:** `401 Unauthorized` or `Invalid API key`

**Fix:**
- Verify LLM_API_KEY in `.env` is correct (copy from console.groq.com again)
- Ensure no trailing spaces in the key

### Frontend won't connect to backend

**Error:** `Failed to fetch from localhost:8000`

**Fix:**
- Ensure backend is running on port 8000
- Check CORS is enabled in `backend/main.py` (should be: `allow_origins=["http://localhost:3000"]`)

### Port already in use

**Error:** `OSError: Address already in use`

**Fix:**
```powershell
# Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or use a different port:
uvicorn main:app --reload --port 8001
```

---

## Next Steps (Optional)

- **Ollama Local LLM:** Uncomment Ollama variables in `.env` and comment out Groq to use a local LLM instead
- **Database Inspection:** Use MongoDB Atlas UI to view submitted timesheets in the `timesheets` collection
- **Extended Features:** Add authentication, multiple employees, leave management, etc.

---

## What to Update in Your Fork

When you fork this repo on GitHub, update these files:

1. **backend/.env** — Add your actual credentials:
   - `MONGODB_URI` (with real MongoDB password)
   - `LLM_API_KEY` (your Groq key)

2. **README.md** — Add your own project description and links

3. **.gitignore** — Already includes `.env`, so credentials won't be committed

**Never commit `.env` with real secrets!**

---

## Useful Commands

```powershell
# Check backend status
curl http://localhost:8000/api/status

# Restart backend (Ctrl+C then re-run uvicorn)

# Clear browser cache if UI looks wrong
# In browser DevTools: Settings → Storage → Clear site data

# View MongoDB data (in MongoDB Atlas UI)
# Go to Database → Collections → browse timesheets

# View backend logs
# Check terminal where uvicorn is running
```

---

## Questions?

Check the main [README.md](README.md) for tech stack details and project structure.
