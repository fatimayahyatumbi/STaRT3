#!/bin/bash

# Startup script for NYSE Stock Analysis Platform

echo "Starting NYSE Stock Analysis Platform..."

# Check if Redis is running
if ! redis-cli ping > /dev/null 2>&1; then
    echo "Warning: Redis is not running. Starting Redis..."
    redis-server --daemonize yes
    sleep 2
fi

# Start precomputation worker in background
if [ "$PRECOMPUTE_WORKER_ENABLED" != "false" ]; then
    echo "Starting precomputation worker..."
    python precompute_worker.py &
    WORKER_PID=$!
    echo "Precomputation worker started (PID: $WORKER_PID)"
fi

# Start Flask app
echo "Starting Flask API server..."
python app.py


