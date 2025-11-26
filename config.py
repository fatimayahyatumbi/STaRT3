"""
Configuration for NYSE Stock Analysis Platform
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
NYSE_API_KEY = os.getenv('NYSE_API_KEY', '')  # For Alpha Vantage or similar
YAHOO_FINANCE_ENABLED = os.getenv('YAHOO_FINANCE_ENABLED', 'true').lower() == 'true'

# Redis Configuration
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
REDIS_DB = int(os.getenv('REDIS_DB', 0))
REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', None)

# PostgreSQL Configuration
POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')
POSTGRES_PORT = int(os.getenv('POSTGRES_PORT', 5432))
POSTGRES_DB = os.getenv('POSTGRES_DB', 'stock_analysis')
POSTGRES_USER = os.getenv('POSTGRES_USER', 'postgres')
POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'postgres')

# Cache TTLs (seconds)
CACHE_TTL_KLINES = 60  # 1 minute for price data
CACHE_TTL_COMPANY = 3600  # 1 hour for company info
CACHE_TTL_FUNDAMENTALS = 3600  # 1 hour for fundamentals
CACHE_TTL_ANALYSIS = 300  # 5 minutes for full analysis
CACHE_TTL_PATTERNS = 600  # 10 minutes for patterns

# Technical Indicators
RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
SMA_SHORT = 20
SMA_LONG = 50
BOLLINGER_PERIOD = 20
BOLLINGER_STD = 2
ATR_PERIOD = 14
STOCHASTIC_PERIOD = 14

# Pattern Detection
PATTERN_TIMEOUT = 15.0  # seconds
PATTERN_MAX_BARS = 200
ELLIOTT_MIN_STRENGTH = 30
ELLIOTT_MIN_QUALITY = 0.5

# Recommendation Thresholds
STRONG_BUY_THRESHOLD = 60
BUY_THRESHOLD = 15
SELL_THRESHOLD = -15
STRONG_SELL_THRESHOLD = -60

# Component Weights (Risk-On regime)
WEIGHT_TECHNICAL = 0.40
WEIGHT_PATTERNS = 0.30
WEIGHT_NEWS = 0.20
WEIGHT_PRICE_ACTION = 0.10

# Liquidity Gates (USD for NYSE)
LIQUIDITY_THRESHOLD_BLUE_CHIP = 10_000_000  # $10M average value traded
LIQUIDITY_THRESHOLD_OTHER = 5_000_000  # $5M average value traded

# Position Sizing
RISK_PER_TRADE = 0.01  # 1% of equity
FULL_POSITION_CONSERVATIVE = 0.03  # 3% of equity
FULL_POSITION_MODERATE = 0.05  # 5% of equity
FULL_POSITION_AGGRESSIVE = 0.08  # 8% of equity

# Precomputation
PRECOMPUTE_WORKER_ENABLED = os.getenv('PRECOMPUTE_WORKER_ENABLED', 'true').lower() == 'true'
PRECOMPUTE_POPULAR_SYMBOLS = [
    'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'NVDA', 'JPM', 'V', 'JNJ',
    'WMT', 'PG', 'MA', 'UNH', 'HD', 'DIS', 'BAC', 'ADBE', 'PYPL', 'NFLX'
]
PRECOMPUTE_INTERVAL_MINUTES = 5  # Run every 5 minutes during market hours

# ML Configuration
ML_MODEL_PATH = os.getenv('ML_MODEL_PATH', 'models/signal_model.pkl')
ML_ENABLED = os.getenv('ML_ENABLED', 'true').lower() == 'true'
ML_MIN_SAMPLES = 100  # Minimum samples needed to train

# Rate Limiting
RATE_LIMIT_REQUESTS = 100
RATE_LIMIT_WINDOW = 60  # seconds

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')


