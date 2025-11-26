# Launch Guide

## Quick Start

### Backend (Flask API)

```bash
# Start Redis (if not running)
redis-server --daemonize yes

# Start Flask API
python3 app.py
```

API will be available at: `http://localhost:5000`

### Frontend (React)

```bash
cd frontend
npm install  # First time only
npm start
```

Frontend will be available at: `http://localhost:3000`

## Health Check

Test the API:
```bash
curl http://localhost:5000/api/health
```

## Services Status

- ✅ Redis: Running (required for caching)
- ✅ Flask API: Running on port 5000
- ✅ Frontend: Start with `npm start` in frontend directory

## Trading Features

Once launched:
- **Alpaca (NYSE)**: Configure API keys in `.env` for stock trading
- **Binance (Crypto)**: ✅ Already configured and ready!

## Troubleshooting

**Port already in use:**
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9

# Kill process on port 3000
lsof -ti:3000 | xargs kill -9
```

**Redis not running:**
```bash
redis-server --daemonize yes
```

**Missing dependencies:**
```bash
pip install -r requirements.txt
cd frontend && npm install
```


