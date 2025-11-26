# NYSE Stock Analysis Platform - Complete System Specification

**Version:** 3.0  
**Last Updated:** November 2025  
**Status:** Production Ready

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Architecture](#system-architecture)
3. [Data Flow & Processing](#data-flow--processing)
4. [Core Components](#core-components)
5. [API Specifications](#api-specifications)
6. [Performance Optimizations](#performance-optimizations)
7. [ML & Analytics](#ml--analytics)
8. [Frontend Architecture](#frontend-architecture)
9. [Security & Compliance](#security--compliance)
10. [Deployment & Operations](#deployment--operations)
11. [Testing Strategy](#testing-strategy)
12. [Monitoring & Observability](#monitoring--observability)

---

## 1. Executive Summary

### 1.1 Overview

The NYSE Stock Analysis Platform is a high-performance, real-time stock analysis system designed for professional traders and institutional investors. It provides:

- **Sub-100ms response times** for cached analyses
- **ML-enhanced signal scoring** for edge calculation
- **Professional-grade UI** matching Bloomberg Terminal aesthetics
- **Precomputed analyses** for popular symbols
- **Real-time pattern detection** (Elliott Waves, Smart Money zones)
- **Risk-first approach** with liquidity gates and position sizing

### 1.2 Key Features

| Feature | Description | Performance |
|---------|-------------|-------------|
| Precomputation | Background worker precomputes popular symbols | 5-min intervals |
| Redis Caching | Full analysis caching with TTLs | < 100ms response |
| ML Scoring | RandomForest model for edge calculation | Real-time inference |
| Pattern Detection | Elliott Waves, Hammers, ABC, Smart Money | 1-3s (cached) |
| Dual UI Modes | Simple & Advanced views | Instant switching |
| Real-time Updates | WebSocket support for live prices | < 50ms latency |

### 1.3 Technology Stack

**Backend:**
- Python 3.8+
- Flask (REST API)
- Redis (Caching)
- PostgreSQL (Optional, for historical data)
- Celery/APScheduler (Background tasks)
- scikit-learn (ML models)

**Frontend:**
- React 18+
- Plotly.js (Charts)
- WebSocket (Real-time updates)
- CSS3 (Professional styling)

**Data Sources:**
- Yahoo Finance API (NYSE data)
- Future: Alpha Vantage, IEX Cloud

---

## 2. System Architecture

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (React)                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │  Watchlist│  │  Chart   │  │ Analysis │  │  Orders  │     │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘     │
└─────────────────────────────────────────────────────────────┘
                            │
                    HTTP/WebSocket
                            │
┌─────────────────────────────────────────────────────────────┐
│                    Flask API Server                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Endpoints   │  │   Caching    │  │   ML Model   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
         │                    │                    │
    ┌────┴────┐         ┌────┴────┐         ┌────┴────┐
    │  Redis  │         │  Worker │         │  Model   │
    │  Cache  │         │ (Celery)│         │ Storage  │
    └─────────┘         └─────────┘         └─────────┘
         │                    │
    ┌────┴────────────────────┴────┐
    │      Data Processing Layer     │
    │  ┌──────────┐  ┌──────────┐   │
    │  │ Technical│  │ Pattern  │   │
    │  │ Analysis │  │ Detection│   │
    │  └──────────┘  └──────────┘   │
    └────────────────────────────────┘
                    │
            ┌───────┴────────┐
            │                │
    ┌───────▼──────┐  ┌──────▼──────┐
    │   yfinance   │  │  Future APIs │
    │   (NYSE)     │  │ (Alpha Vantage)│
    └──────────────┘  └──────────────┘
```

### 2.2 Component Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Application Layer                         │
├─────────────────────────────────────────────────────────────┤
│  app.py                                                       │
│  ├── GET /api/stock/<symbol>                                 │
│  ├── GET /api/recommendation/<symbol>                        │
│  ├── POST /api/backtest                                       │
│  └── POST /api/precompute/<symbol>                            │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│                    Business Logic Layer                       │
├─────────────────────────────────────────────────────────────┤
│  recommendation_engine.py                                     │
│  ├── Composite Scoring                                        │
│  ├── EWMA Smoothing                                          │
│  ├── Regime-Aware Weights                                    │
│  └── ML Edge Scoring                                         │
│                                                               │
│  technical_analysis.py                                       │
│  ├── RSI, MACD, Moving Averages                              │
│  ├── Bollinger Bands, Stochastic                             │
│  ├── ATR, Volume Analysis                                    │
│  └── Support/Resistance                                      │
│                                                               │
│  pattern_recognition.py                                      │
│  ├── Elliott Wave Detection                                  │
│  ├── Hammer Patterns                                         │
│  ├── ABC Corrections                                         │
│  └── Smart Money Zones                                        │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│                    Data Layer                                 │
├─────────────────────────────────────────────────────────────┤
│  data_fetcher.py                                             │
│  ├── get_stock_data()                                        │
│  ├── get_stock_info()                                        │
│  └── get_current_price()                                     │
│                                                               │
│  cache_manager.py                                            │
│  ├── get_analysis()                                          │
│  ├── set_analysis()                                           │
│  └── invalidate_symbol()                                     │
│                                                               │
│  precompute_worker.py                                        │
│  ├── precompute_symbol()                                     │
│  ├── precompute_batch()                                       │
│  └── run_continuous()                                        │
└─────────────────────────────────────────────────────────────┘
```

### 2.3 Data Flow

#### 2.3.1 Request Flow (Cached)

```
User Request
    │
    ├─→ Check Redis Cache
    │       │
    │       ├─→ Cache Hit (< 100ms)
    │       │       │
    │       │       ├─→ Update Last Candle (light recomputation)
    │       │       │
    │       │       └─→ Return Response
    │       │
    │       └─→ Cache Miss
    │               │
    │               └─→ Full Computation (1-3s)
    │                       │
    │                       ├─→ Fetch Data
    │                       ├─→ Calculate Indicators
    │                       ├─→ Detect Patterns (conditional)
    │                       ├─→ Generate Recommendation
    │                       ├─→ Cache Result
    │                       └─→ Return Response
```

#### 2.3.2 Precomputation Flow

```
Worker Trigger (every 5 min)
    │
    ├─→ For each popular symbol:
    │       │
    │       ├─→ Fetch Latest Data
    │       ├─→ Calculate All Indicators
    │       ├─→ Run Full Pattern Detection
    │       ├─→ Generate Recommendation
    │       └─→ Store in Redis Cache
    │
    └─→ Log Results
```

---

## 3. Data Flow & Processing

### 3.1 Data Sources

**Primary:** Yahoo Finance (yfinance)
- Historical OHLCV data
- Company information
- Fundamentals (P/E, Market Cap, etc.)
- Real-time prices

**Future Sources:**
- Alpha Vantage (alternative data)
- IEX Cloud (institutional-grade)
- Polygon.io (real-time quotes)

### 3.2 Data Processing Pipeline

```
Raw Data (yfinance)
    │
    ├─→ Data Validation
    │       ├─→ Check for missing values
    │       ├─→ Handle corporate actions
    │       └─→ Normalize timestamps
    │
    ├─→ Technical Analysis
    │       ├─→ RSI (14-period)
    │       ├─→ MACD (12, 26, 9)
    │       ├─→ Moving Averages (SMA 20, 50)
    │       ├─→ Bollinger Bands (20, 2σ)
    │       ├─→ Stochastic (14-period)
    │       ├─→ ATR (14-period)
    │       └─→ Volume Analysis
    │
    ├─→ Pattern Recognition
    │       ├─→ Elliott Wave Impulses
    │       ├─→ Hammer Patterns
    │       ├─→ ABC Corrections
    │       └─→ Smart Money Zones
    │
    ├─→ Recommendation Engine
    │       ├─→ Component Scoring
    │       ├─→ EWMA Smoothing
    │       ├─→ Regime Detection
    │       ├─→ ML Edge Scoring
    │       └─→ Position Sizing
    │
    └─→ Response Assembly
            ├─→ Format JSON
            ├─→ Add Metadata
            └─→ Cache Result
```

### 3.3 Caching Strategy

| Data Type | TTL | Invalidation | Storage |
|-----------|-----|--------------|---------|
| Full Analysis | 300s (5 min) | Time-based | Redis |
| Indicators | 300s | Time-based | Redis |
| Patterns | 600s (10 min) | Time-based | Redis |
| Stock Data | 60s (1 min) | Time-based | Redis |
| Company Info | 3600s (1 hr) | Manual | Redis |

**Cache Keys:**
- `analysis:{symbol}` - Full analysis
- `indicators:{symbol}` - Technical indicators
- `patterns:{symbol}` - Detected patterns
- `stock_data:{symbol}:{period}` - OHLCV data

---

## 4. Core Components

### 4.1 Data Fetcher (`data_fetcher.py`)

**Purpose:** Fetch market data from Yahoo Finance

**Key Methods:**
- `get_stock_data(symbol, period)` - Historical OHLCV
- `get_stock_info(symbol)` - Company info & fundamentals
- `get_current_price(symbol)` - Latest price

**Rate Limiting:**
- 0.6s minimum between requests
- Token bucket algorithm
- Exponential backoff on errors

### 4.2 Technical Analyzer (`technical_analysis.py`)

**Purpose:** Calculate all technical indicators

**Indicators:**
1. **RSI** (14-period)
   - Formula: `100 - (100 / (1 + RS))`
   - Scoring: ±20 points based on level and trend

2. **MACD** (12, 26, 9)
   - Components: MACD line, Signal line, Histogram
   - Scoring: ±25 points based on histogram

3. **Moving Averages**
   - SMA 20, SMA 50, EMA 12, EMA 26
   - Scoring: ±25 points based on price position

4. **Bollinger Bands** (20, 2σ)
   - Scoring: ±10 points (oversold/overbought)

5. **Stochastic** (14-period)
   - Scoring: ±10 points

6. **ATR** (14-period)
   - Used for stop loss and target calculation

7. **Volume Analysis**
   - Current vs 20-day average
   - Value traded (liquidity gates)

8. **Support/Resistance**
   - Local extrema clustering
   - Nearest 2 levels each

### 4.3 Pattern Recognizer (`pattern_recognition.py`)

**Purpose:** Detect chart patterns with timeout protection

**Patterns:**

1. **Elliott Wave Impulses**
   - Structure: 5-wave pattern (1-2-3-4-5)
   - Detection: ZigZag algorithm + validation rules
   - Scoring: Up to +10 points (quality ≥ 0.5, strength ≥ 30)

2. **Hammer Patterns**
   - Criteria: Small body (≤30%), long lower shadow (≥60%)
   - Scoring: Up to +15 points (with trend confirmation)

3. **ABC Corrections**
   - Structure: 3-wave correction
   - Scoring: ±8 points

4. **Smart Money Zones**
   - Detection: End of Wave 2 (40-65% retrace)
   - Scoring: Up to +20 points per signal

**Performance:**
- Timeout: 15s (20s in API)
- Data limit: Last 200 bars
- Progressive timeout checks

### 4.4 Recommendation Engine (`recommendation_engine.py`)

**Purpose:** Generate BUY/SELL recommendations

**Scoring System:**

| Component | Weight | Clamp | Description |
|-----------|--------|-------|-------------|
| Technical | 40% | ±60 | RSI, MACD, MAs, etc. |
| Patterns | 30% | ±20/±25/±40 | Based on volume/SM |
| News | 20% | ±10 | Sentiment (disabled) |
| Price Action | 10% | ±20 | Trend, S/R position |

**Composite Score Formula:**
```
Composite = (Technical × 0.40) + (Pattern × 0.30) + 
            (News × 0.20) + (Price × 0.10)
```

**Recommendation Thresholds:**
- STRONG_BUY: ≥ +60
- BUY: +15 to +59
- HOLD: -14 to +14
- SELL: -15 to -59
- STRONG_SELL: ≤ -60

**EWMA Smoothing:**
- Half-lives: 2-3 days
- Reduces flip-flops
- Maintains last 10 values

**ML Edge Scoring:**
- Features: RSI, MACD, ATR%, pattern counts, composite
- Output: Probability of positive return
- Adjustment: Up to ±10% on composite score

### 4.5 Cache Manager (`cache_manager.py`)

**Purpose:** Redis-based caching layer

**Operations:**
- `get_analysis(symbol)` - Get cached analysis
- `set_analysis(symbol, data, ttl)` - Cache analysis
- `invalidate_symbol(symbol)` - Clear all cache for symbol

**Serialization:** Pickle (for complex objects)

### 4.6 Precomputation Worker (`precompute_worker.py`)

**Purpose:** Background precomputation of popular symbols

**Features:**
- Runs every 5 minutes (configurable)
- Precomputes popular symbols list
- Full pattern detection enabled
- Stores results in Redis

**Configuration:**
- `PRECOMPUTE_POPULAR_SYMBOLS`: List of symbols
- `PRECOMPUTE_INTERVAL_MINUTES`: Update frequency

### 4.7 ML Model (`ml_model.py`)

**Purpose:** ML-enhanced signal scoring

**Model:**
- Type: RandomForest Classifier
- Features: 7 features (RSI, MACD, ATR%, patterns, composite)
- Output: Probability of positive return
- Training: Via backtest endpoint

**Training Process:**
1. Collect historical signals via `/api/backtest`
2. Extract features for each signal
3. Label outcomes (positive/negative return)
4. Train RandomForest model
5. Save to `models/signal_model.pkl`

---

## 5. Trading Integration

### 5.1 Alpaca Paper Trading

**Purpose:** Execute paper trades on NYSE stocks

**Configuration:**
- API Key: `ALPACA_API_KEY` (environment variable)
- API Secret: `ALPACA_API_SECRET` (environment variable)
- Endpoint: `https://paper-api.alpaca.markets`

**Features:**
- Market and Limit orders
- Buy and Sell orders
- Order status tracking
- Account information
- Position management
- Real-time quotes

**Client:** `alpaca_client.py`

### 5.2 Binance Testnet

**Purpose:** Execute test trades on crypto assets

**Configuration:**
- API Key: `BINANCE_API_KEY` (environment variable)
- API Secret: `BINANCE_API_SECRET` (environment variable)
- Endpoint: `https://testnet.binance.vision`

**Features:**
- Market, Limit, Stop Loss orders
- Crypto trading pairs (BTCUSDT, ETHUSDT, etc.)
- Order book depth
- 24h ticker statistics
- Account balance

**Client:** `binance_client.py`

### 5.3 Order Manager

**Purpose:** Unified order execution and logging

**Features:**
- Multi-exchange support (Alpaca, Binance)
- Order logging to Redis
- Order status tracking
- Order history retrieval

**Components:**
- `order_manager.py` - Order execution and logging
- Redis storage for order logs
- 30-day order retention

## 6. API Specifications

### 6.1 GET `/api/stock/<symbol>`

**Purpose:** Get complete stock analysis

**Query Parameters:**
- `period` (optional): `1d`, `1w`, `1m`, `3m`, `6m`, `1y` (default: `1y`)
- `deep` (optional): `true`/`false` - Full pattern detection (default: `false`)
- `force_refresh` (optional): `true`/`false` - Bypass cache (default: `false`)

**Response (200 OK):**
```json
{
  "ok": true,
  "symbol": "AAPL",
  "as_of": "2025-11-15T10:30:00Z",
  "indicators_as_of": "2025-11-15T10:30:00Z",
  "patterns_as_of": "2025-11-15T10:30:00Z",
  "stock_info": {
    "longName": "Apple Inc.",
    "current_price": 175.50,
    "marketCap": 2800000000000,
    "peRatio": 28.5
  },
  "current_price": 175.50,
  "indicators": { /* technical indicators */ },
  "patterns": { /* detected patterns */ },
  "recommendation": {
    "recommendation": "BUY",
    "confidence": 72.5,
    "composite_score": 35.2,
    "target_price": 185.00,
    "stop_loss": 170.00
  },
  "data_points": 252,
  "processing_time_ms": 45.2
}
```

**Response (404 Not Found):**
```json
{
  "ok": false,
  "error_code": "DATA_UNAVAILABLE",
  "message": "Unable to fetch data for AAPL",
  "symbol": "AAPL"
}
```

**Performance:**
- Cached: < 100ms
- Uncached (no deep): 1-3s
- Uncached (deep): 3-8s

### 6.2 GET `/api/recommendation/<symbol>`

**Purpose:** Fast endpoint returning only recommendation

**Response:**
```json
{
  "ok": true,
  "symbol": "AAPL",
  "recommendation": {
    "recommendation": "BUY",
    "confidence": 72.5
  },
  "as_of": "2025-11-15T10:30:00Z"
}
```

### 6.3 POST `/api/backtest`

**Purpose:** Backtest for ML training data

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
  "period": {
    "from": "2024-01-01",
    "to": "2024-12-31"
  },
  "results": {
    "total_signals": 45,
    "win_rate": 0.62,
    "avg_return": 0.045,
    "max_drawdown": -0.12,
    "sharpe_ratio": 1.35,
    "signals": [ /* array of signals */ ]
  }
}
```

### 6.4 POST `/api/precompute/<symbol>`

**Purpose:** Manually trigger precomputation

**Query Parameters:**
- `deep` (optional): `true`/`false` - Full patterns (default: `true`)

**Response:**
```json
{
  "ok": true,
  "symbol": "AAPL",
  "message": "Precomputation completed",
  "precomputed_at": "2025-11-15T10:30:00Z"
}
```

### 6.5 POST `/api/trade/execute`

**Purpose:** Execute a trade order

**Request Body:**
```json
{
  "symbol": "AAPL",
  "side": "buy",
  "order_type": "market",
  "quantity": 10,
  "price": 175.50,
  "exchange": "alpaca"
}
```

**Response:**
```json
{
  "ok": true,
  "order": {
    "order_id": "12345",
    "symbol": "AAPL",
    "side": "BUY",
    "order_type": "MARKET",
    "quantity": 10,
    "status": "submitted",
    "timestamp": "2025-11-15T10:30:00Z"
  },
  "message": "Order executed successfully"
}
```

### 6.6 GET `/api/trade/orders`

**Purpose:** Get order history

**Query Parameters:**
- `limit` (optional): Number of orders to return (default: 50)

**Response:**
```json
{
  "ok": true,
  "orders": [
    {
      "order_id": "12345",
      "symbol": "AAPL",
      "side": "BUY",
      "order_type": "MARKET",
      "quantity": 10,
      "price": null,
      "status": "filled",
      "filled_qty": 10,
      "filled_price": 175.50,
      "timestamp": "2025-11-15T10:30:00Z",
      "exchange": "alpaca"
    }
  ],
  "count": 1
}
```

### 6.7 GET `/api/trade/order/<order_id>`

**Purpose:** Get specific order details

**Response:**
```json
{
  "ok": true,
  "order": {
    "order_id": "12345",
    "symbol": "AAPL",
    "side": "BUY",
    "order_type": "MARKET",
    "quantity": 10,
    "status": "filled",
    "timestamp": "2025-11-15T10:30:00Z"
  }
}
```

### 6.8 GET `/api/trade/orderbook/<symbol>`

**Purpose:** Get order book for a symbol

**Query Parameters:**
- `exchange` (optional): `alpaca` or `binance` (default: `alpaca`)
- `limit` (optional): Number of levels (default: 20)

**Response:**
```json
{
  "ok": true,
  "symbol": "AAPL",
  "exchange": "alpaca",
  "bids": [[175.50, 100], [175.49, 200]],
  "asks": [[175.51, 150], [175.52, 300]],
  "last_price": 175.50
}
```

### 6.9 GET `/api/trade/price/<symbol>`

**Purpose:** Get current price

**Query Parameters:**
- `exchange` (optional): `alpaca` or `binance` (default: `alpaca`)

**Response:**
```json
{
  "ok": true,
  "symbol": "AAPL",
  "exchange": "alpaca",
  "price": 175.50,
  "bid": 175.49,
  "ask": 175.51
}
```

### 6.10 GET `/api/trade/account`

**Purpose:** Get account information

**Query Parameters:**
- `exchange` (optional): `alpaca` or `binance` (default: `alpaca`)

**Response:**
```json
{
  "ok": true,
  "exchange": "alpaca",
  "account": {
    "buying_power": 100000.00,
    "cash": 50000.00,
    "portfolio_value": 150000.00
  }
}
```

### 6.11 GET `/api/health`

**Purpose:** Health check and system status

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2025-11-15T10:30:00Z",
  "cache": {
    "connected": true,
    "used_memory": "45.2MB",
    "keyspace": 1250
  },
  "ml_enabled": true
}
```

---

## 7. Performance Optimizations

### 6.1 Caching Strategy

**Multi-Level Caching:**
1. **Redis Cache** - Full analyses (5 min TTL)
2. **In-Memory Cache** - Recent requests (optional)
3. **CDN Cache** - Static assets (frontend)

**Cache Invalidation:**
- Time-based (TTL expiration)
- Manual (via API)
- Event-based (on data updates)

### 6.2 Precomputation

**Popular Symbols:**
- Precomputed every 5 minutes
- Full pattern detection enabled
- Stored in Redis with 5-min TTL

**Benefits:**
- 100x faster response for popular symbols
- Reduced API load
- Better user experience

### 6.3 Conditional Processing

**Pattern Detection:**
- Light mode: Hammers only (< 0.5s)
- Deep mode: Full patterns (1-3s)
- Triggered by: `?deep=true` or popular symbol

**Data Limiting:**
- Pattern detection: Last 200 bars max
- Prevents performance degradation on large datasets

### 6.4 Timeout Management

**Pattern Detection:**
- Default timeout: 15s (20s in API)
- Progressive checks: Skip slow operations
- Error resilience: Partial results returned

### 6.5 Rate Limiting

**Client-Side:**
- 0.6s minimum between requests
- Token bucket algorithm
- Exponential backoff

**Server-Side:**
- 100 requests/minute per IP
- Redis-based rate limiting (future)

---

## 8. ML & Analytics

### 7.1 ML Model Architecture

**Model Type:** RandomForest Classifier

**Features (7):**
1. RSI value
2. MACD histogram
3. ATR percentage
4. Hammers count
5. Elliott impulses count
6. Smart Money count
7. Composite score

**Output:**
- Probability of positive return (0-1)
- Converted to edge score (-1 to +1)

### 7.2 Training Pipeline

```
Historical Data
    │
    ├─→ Backtest Endpoint
    │       │
    │       ├─→ Bar-by-bar analysis
    │       ├─→ Signal generation
    │       └─→ Outcome labeling
    │
    ├─→ Feature Extraction
    │       │
    │       └─→ Training samples
    │
    ├─→ Model Training
    │       │
    │       ├─→ Train/Test Split (80/20)
    │       ├─→ RandomForest Training
    │       └─→ Evaluation
    │
    └─→ Model Persistence
            │
            └─→ models/signal_model.pkl
```

### 7.3 Inference

**Real-Time:**
- Extract features from current analysis
- Predict probability of positive return
- Adjust composite score by up to ±10%
- Update confidence based on ML edge

**Performance:**
- Inference time: < 10ms
- No impact on API response time

### 7.4 Backtesting

**Purpose:**
- Collect training data
- Validate strategy performance
- Tune thresholds

**Metrics:**
- Win rate
- Average return
- Max drawdown
- Sharpe ratio

---

## 9. Frontend Architecture

### 9.1 Trading Components

**Order Panel:**
- Symbol selection
- Exchange selection (Alpaca/Binance)
- Order type (Market/Limit)
- Quantity input
- Price input (for limit orders)
- BUY/SELL buttons
- Real-time execution feedback

**Order Book:**
- Real-time bid/ask display
- Price levels with quantities
- Spread calculation
- Last price display
- Auto-refresh (2-second intervals)

**Order History:**
- Complete order log
- Status tracking (pending, filled, cancelled)
- Timestamp display
- Price and quantity
- Exchange information
- Auto-refresh (5-second intervals)

### 9.2 Real-Time Updates

**Order Book:**
- WebSocket connection (future)
- Polling fallback (2-second intervals)
- Bid/ask depth visualization

**Order History:**
- Polling (5-second intervals)
- Status updates
- New order notifications

### 8.1 Component Structure

```
App.js
├── Header (Mode Toggle, Settings)
├── Main Layout
│   ├── Watchlist Panel
│   ├── Chart Panel
│   ├── Analysis Panel
│   ├── Order Panel
│   └── News Panel
└── Footer (Status Bar)
```

### 8.2 UI Modes

**Simple Mode:**
- Single recommendation card
- Key metrics only
- Fast decision-making

**Advanced Mode:**
- Multi-panel layout
- Full analysis details
- Professional trading interface

### 8.3 Real-Time Updates

**WebSocket Integration:**
- Price updates (< 50ms latency)
- Analysis refresh on new data
- Watchlist updates

**Polling Fallback:**
- 5-second intervals
- Automatic fallback if WebSocket fails

---

## 10. Security & Compliance

### 9.1 Security Measures

**API Security:**
- CORS configuration
- Rate limiting
- Input validation
- Error handling (no sensitive data leaks)

**Data Security:**
- Redis password protection
- Environment variables for secrets
- No API keys in code

### 9.2 Compliance

**Data Usage:**
- Yahoo Finance Terms of Service
- Rate limiting compliance
- No redistribution of data

---

## 11. Deployment & Operations

### 11.1 Trading Setup

**Alpaca Configuration:**
1. Sign up for Alpaca paper trading account
2. Get API key and secret
3. Set environment variables:
   ```bash
   export ALPACA_API_KEY="your_key"
   export ALPACA_API_SECRET="your_secret"
   ```

**Binance Configuration:**
1. Sign up for Binance testnet account
2. Get API key and secret
3. Set environment variables:
   ```bash
   export BINANCE_API_KEY="your_key"
   export BINANCE_API_SECRET="your_secret"
   ```

### 10.1 Environment Setup

**Requirements:**
- Python 3.8+
- Redis server
- Node.js 18+ (frontend)

**Configuration:**
- Environment variables (`.env`)
- Config file (`config.py`)

### 10.2 Deployment

**Backend:**
```bash
# Install dependencies
pip install -r requirements.txt

# Start Redis
redis-server

# Start worker
python precompute_worker.py &

# Start API
python app.py
# Or with gunicorn:
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

**Frontend:**
```bash
cd frontend
npm install
npm start  # Development
npm run build  # Production
```

### 10.3 Monitoring

**Health Checks:**
- `/api/health` endpoint
- Cache statistics
- ML model status

**Logging:**
- Python logging module
- Log levels: DEBUG, INFO, WARNING, ERROR
- File-based logging (optional)

---

## 12. Testing Strategy

### 11.1 Unit Tests

**Components:**
- Technical indicators calculation
- Pattern detection algorithms
- Recommendation engine scoring
- Cache operations

### 11.2 Integration Tests

**API Endpoints:**
- Request/response validation
- Error handling
- Cache behavior

### 11.3 Performance Tests

**Metrics:**
- Response times (cached/uncached)
- Cache hit rates
- Memory usage
- CPU utilization

---

## 13. Monitoring & Observability

### 12.1 Metrics

**Performance:**
- API response times
- Cache hit rates
- Precomputation success rate
- ML inference time

**Business:**
- Popular symbols
- Recommendation distribution
- User engagement

### 12.2 Alerts

**Critical:**
- Redis connection failure
- API errors > 5%
- Cache hit rate < 50%

**Warning:**
- Precomputation failures
- ML model errors
- High response times

---

## Appendix A: Trading Features

### Order Types

**Market Orders:**
- Execute immediately at current market price
- No price required
- Fastest execution

**Limit Orders:**
- Execute only at specified price or better
- Price required
- May not fill immediately

### Order Status

- `pending` - Order created, not yet submitted
- `submitted` - Order submitted to exchange
- `filled` - Order completely executed
- `partially_filled` - Order partially executed
- `cancelled` - Order cancelled
- `rejected` - Order rejected by exchange
- `expired` - Order expired

### Exchange Support

**Alpaca (NYSE):**
- Stocks, ETFs
- Market and Limit orders
- Paper trading (no real money)

**Binance (Crypto):**
- Cryptocurrencies
- Market, Limit, Stop Loss orders
- Testnet (no real money)

## Appendix B: Configuration Reference

See `config.py` for all configuration options.

## Appendix C: API Error Codes

- `DATA_UNAVAILABLE` - Unable to fetch data
- `INSUFFICIENT_DATA` - Not enough data for analysis
- `LIQUIDITY_FAILED` - Liquidity gate failed
- `TIMEOUT` - Request timeout
- `RATE_LIMIT` - Rate limit exceeded
- `INTERNAL_ERROR` - Server error

## Appendix D: Glossary

- **ATR**: Average True Range (volatility measure)
- **EWMA**: Exponentially Weighted Moving Average
- **OHLCV**: Open, High, Low, Close, Volume
- **RSI**: Relative Strength Index
- **MACD**: Moving Average Convergence Divergence
- **SMA**: Simple Moving Average
- **EMA**: Exponential Moving Average
- **TTL**: Time To Live (cache expiration)

---

**End of Specification**

