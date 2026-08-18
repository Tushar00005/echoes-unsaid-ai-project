# Quick Start Guide - Echoes of the Unsaid

## Prerequisites
- Python 3.13 ✅
- Node.js ✅
- MySQL Server (for full functionality)

## Setup Status
✅ All dependencies installed
✅ Configuration files created
✅ Frontend builds successfully
✅ Backend imports correctly

## Running the Backend

```powershell
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

**API Health Check:**
`GET http://localhost:8000/` should return:
```json
{"status": "ok", "app": "Echoes of the Unsaid"}
```

## Running the Frontend

```powershell
cd frontend
npm run dev
```

**Expected Output:**
```
  VITE v5.4.21  ready in XX ms

  ➜  Local:   http://127.0.0.1:5173/
  ➜  press h + enter to show help
```

Frontend will be available at: `http://localhost:5173`

## Configuration
- Backend API: `http://localhost:8000`
- Frontend Dev Server: `http://localhost:5173`
- Database: `localhost:3306`
- Default Database User: `echoes_user`

## Notes
- Ensure `.env` file is configured in backend/ directory
- MySQL server must be running for full app functionality
- Frontend dev server auto-reloads on file changes
- Backend dev server auto-reloads on file changes

## Troubleshooting

### "Database connection refused"
- Ensure MySQL server is running
- Check connection details in `.env` file
- Default: `localhost:3306`, user: `echoes_user`

### "Module not found" errors
- Ensure `.venv` is activated or path is correct
- Run pip install again: `.venv\Scripts\python.exe -m pip install -r requirements.txt`

### Frontend build errors
- Clear node_modules: `rm -r node_modules`
- Reinstall: `npm install`

## All Systems Status
✅ Backend: Ready to run
✅ Frontend: Ready to run
✅ Database: Configured (needs MySQL running)
