# Port Configuration Fix

## Issue
Port 5000 was being used by Apple's AirPlay service, causing 403 Forbidden errors.

## Solution
Changed Flask backend to use **port 5001** instead.

## Updated Configuration

**Backend (app.py):**
- Port: **5001** (changed from 5000)

**Frontend (config.js):**
- API URL: `http://localhost:5001` (changed from 5000)

**Frontend (package.json):**
- Proxy: `http://localhost:5001` (changed from 5000)

## Restart Required

After this change, you need to:

1. **Restart Flask backend:**
   ```bash
   # Kill existing process
   lsof -ti:5001 | xargs kill -9
   
   # Start on new port
   python3 app.py
   ```

2. **Restart React frontend:**
   ```bash
   cd frontend
   # Stop current process (Ctrl+C)
   npm start
   ```

## New URLs

- **Backend API:** http://localhost:5001
- **Frontend UI:** http://localhost:3000

The frontend will automatically connect to the backend on port 5001.


