# Quick Fix for 403 Errors

## Problem
Frontend getting 403 Forbidden errors because:
1. Port 5000 is used by Apple AirPlay
2. Backend wasn't running on correct port

## Solution Applied

✅ **Changed backend port to 5001**
✅ **Updated frontend to use port 5001**
✅ **Fixed all API calls to use absolute URLs**

## What Changed

1. **app.py** - Port changed to 5001
2. **frontend/src/config.js** - API URL set to http://localhost:5001
3. **frontend/package.json** - Proxy updated to port 5001
4. **All frontend components** - Now use `${API_URL}/api/...` instead of `/api/...`

## To Fix the Frontend

The frontend needs to be restarted to pick up the changes:

```bash
# In the frontend terminal, press Ctrl+C to stop
# Then restart:
cd frontend
npm start
```

The frontend will now connect to the backend on port 5001.

## Test

Once both servers are running:
- Backend: http://localhost:5001/api/health
- Frontend: http://localhost:3000

The 403 errors should be resolved!


