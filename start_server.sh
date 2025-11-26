#!/bin/bash

echo "🚀 Starting NYSE Stock Analysis Platform..."

# Check if port 5000 is in use
if lsof -ti:5000 > /dev/null 2>&1; then
    echo "⚠️  Port 5000 is already in use"
    echo "   Stopping existing process..."
    lsof -ti:5000 | xargs kill -9 2>/dev/null
    sleep 2
fi

# Check Python dependencies
echo "📦 Checking dependencies..."
python3 -c "import flask, redis, pandas, numpy" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Installing missing dependencies..."
    pip3 install -q -r requirements.txt
fi

# Check Redis (optional - will work without it, just slower)
if command -v redis-cli > /dev/null 2>&1; then
    if ! redis-cli ping > /dev/null 2>&1; then
        echo "📦 Starting Redis..."
        redis-server --daemonize yes 2>/dev/null || echo "   Redis not available (caching disabled)"
    else
        echo "✅ Redis is running"
    fi
else
    echo "⚠️  Redis not installed (caching will be disabled)"
fi

# Start Flask server
echo "🌐 Starting Flask API server on http://localhost:5000"
echo ""
python3 app.py


