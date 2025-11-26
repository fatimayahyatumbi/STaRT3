# NYSE Stock Analysis Platform

A high-performance stock analysis platform optimized for NYSE stocks with precomputation, ML-enhanced scoring, and Simple/Advanced UI modes.

## Features

- **Fast API Responses**: Precomputed analyses served from Redis cache (< 100ms typical)
- **ML-Enhanced Scoring**: Simple ML model for edge calculation and signal quality
- **Dual UI Modes**: Simple mode for quick decisions, Advanced mode for detailed analysis
- **Background Precomputation**: Popular symbols precomputed every 5 minutes
- **Smart Caching**: Redis-based caching with automatic invalidation
- **Pattern Detection**: Elliott Waves, Hammers, ABC Corrections, Smart Money zones
- **Risk Management**: Liquidity gates, ATR-based stops, position sizing

## Architecture

### Performance Optimizations

1. **Precomputation Worker**: Runs in background, precomputes analyses for popular symbols
2. **Redis Caching**: Full analyses cached with TTLs (5 min for analysis, 1 min for price data)
3. **Light Recomputation**: API updates only last candle when serving from cache
4. **Conditional Pattern Detection**: Full patterns only for popular symbols or when `?deep=true`

### ML Layer

- Logs historical signals via `/api/backtest` endpoint
- Trains simple RandomForest model on component scores + patterns
- Adjusts confidence and computes "edge score" for recommendations
- Model stored at `models/signal_model.pkl`

## Setup

### Prerequisites

- Python 3.8+
- Redis server
- Node.js 18+ (for frontend)

### Backend Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env with your Redis configuration

# Start Redis (if not running)
redis-server

# Run precomputation worker (in separate terminal)
python precompute_worker.py

# Start Flask app
python app.py
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

## API Endpoints

### GET `/api/stock/<symbol>`

Get complete stock analysis.

**Query Parameters:**
- `period`: 1d, 1w, 1m, 3m, 6m, 1y (default: 1y)
- `deep`: true/false - run full pattern detection (default: false)
- `force_refresh`: true/false - bypass cache (default: false)

**Response:**
```json
{
  "ok": true,
  "symbol": "AAPL",
  "as_of": "2025-11-15T10:30:00Z",
  "stock_info": {...},
  "indicators": {...},
  "patterns": {...},
  "recommendation": {
    "recommendation": "BUY",
    "confidence": 72.5,
    "composite_score": 35.2,
    "target_price": 305.50,
    "stop_loss": 275.00
  }
}
```

### GET `/api/recommendation/<symbol>`

Fast endpoint returning only recommendation (reads from cache).

### POST `/api/backtest`

Backtest endpoint for ML training data collection.

**Request:**
```json
{
  "symbol": "AAPL",
  "from": "2024-01-01",
  "to": "2024-12-31"
}
```

**Response:**
```json
{
  "ok": true,
  "symbol": "AAPL",
  "results": {
    "total_signals": 45,
    "win_rate": 0.62,
    "avg_return": 0.045,
    "max_drawdown": -0.12,
    "sharpe_ratio": 1.35,
    "signals": [...]
  }
}
```

### POST `/api/precompute/<symbol>`

Manually trigger precomputation for a symbol.

## Frontend Modes

### Simple Mode (Default)

Shows:
- Single recommendation (Buy/Hold/Sell)
- Confidence %
- 1-2 main reasons
- Target & stop loss

### Advanced Mode

Shows:
- Component scores breakdown
- Pattern details (Elliott waves, hammers, etc.)
- Smart money zones
- Risk metrics
- Full technical indicators

## Configuration

Edit `config.py` or set environment variables:

- `PRECOMPUTE_POPULAR_SYMBOLS`: List of symbols to precompute
- `PRECOMPUTE_INTERVAL_MINUTES`: How often to run precomputation
- `CACHE_TTL_ANALYSIS`: Cache TTL for full analyses (seconds)
- `ML_ENABLED`: Enable/disable ML model
- `LIQUIDITY_THRESHOLD_BLUE_CHIP`: Minimum average value traded ($)

## Performance

- **Cached requests**: < 100ms
- **Uncached requests**: 1-3 seconds (without deep patterns)
- **Deep pattern detection**: 3-8 seconds (only when `?deep=true`)

## License

MIT


