"""
NYSE Data Fetcher - Fetches market data from Yahoo Finance (NYSE compatible)
"""
import pandas as pd
import time
import logging
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta
import config

# Try to import yfinance, handle compatibility issues
try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except Exception as e:
    YFINANCE_AVAILABLE = False
    import warnings
    warnings.warn(f"yfinance not available: {e}. Some features may be limited.")

logger = logging.getLogger(__name__)


class NYSEDataFetcher:
    """Fetches stock data from Yahoo Finance (NYSE compatible)"""
    
    def __init__(self):
        self.last_request_time = 0
        self.min_request_interval = 0.6  # 0.6 seconds between requests
        
    def _rate_limit(self):
        """Rate limiting to avoid API throttling"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_request_interval:
            time.sleep(self.min_request_interval - elapsed)
        self.last_request_time = time.time()
    
    def get_stock_data(self, symbol: str, period: str = '1y') -> Optional[pd.DataFrame]:
        """
        Fetches historical OHLCV data
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
            
        Returns:
            DataFrame with columns: Date, Open, High, Low, Close, Volume
        """
        if not YFINANCE_AVAILABLE:
            logger.error("yfinance not available")
            return None
        
        try:
            self._rate_limit()
            ticker = yf.Ticker(symbol)
            
            # Map period to yfinance format
            period_map = {
                '1d': '1d',
                '1w': '5d',
                '1m': '1mo',
                '3m': '3mo',
                '6m': '6mo',
                '1y': '1y'
            }
            yf_period = period_map.get(period, '1y')
            
            df = ticker.history(period=yf_period, interval='1d')
            
            if df.empty:
                logger.warning(f"No data returned for {symbol}")
                return None
            
            # Standardize column names
            df = df.reset_index()
            df.columns = [col.lower() if col != 'Date' else 'date' for col in df.columns]
            
            # Ensure date column
            if 'date' not in df.columns and 'Date' in df.columns:
                df.rename(columns={'Date': 'date'}, inplace=True)
            
            # Rename columns to lowercase
            df.columns = df.columns.str.lower()
            
            # Ensure required columns exist
            required_cols = ['date', 'open', 'high', 'low', 'close', 'volume']
            for col in required_cols:
                if col not in df.columns:
                    logger.error(f"Missing column {col} for {symbol}")
                    return None
            
            # Sort by date
            df = df.sort_values('date').reset_index(drop=True)
            
            logger.info(f"Fetched {len(df)} rows for {symbol}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching stock data for {symbol}: {str(e)}")
            return None
    
    def get_stock_info(self, symbol: str) -> Dict:
        """
        Fetches company information and fundamentals
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dict with company info, fundamentals, current price
        """
        if not YFINANCE_AVAILABLE:
            return {
                'longName': symbol,
                'current_price': None,
                'adjustments_applied': False
            }
        
        try:
            self._rate_limit()
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # Get current price
            current_price = None
            try:
                current_data = ticker.history(period='1d', interval='1m')
                if not current_data.empty:
                    current_price = float(current_data['Close'].iloc[-1])
            except:
                pass
            
            if not current_price:
                # Fallback to info
                current_price = info.get('currentPrice') or info.get('regularMarketPrice') or info.get('previousClose')
            
            # Extract key information
            stock_info = {
                'longName': info.get('longName', symbol),
                'shortName': info.get('shortName', symbol),
                'sector': info.get('sector', ''),
                'industry': info.get('industry', ''),
                'marketCap': info.get('marketCap', 0),
                'peRatio': info.get('trailingPE', info.get('forwardPE')),
                'dividendYield': info.get('dividendYield', 0) * 100 if info.get('dividendYield') else 0,
                'current_price': float(current_price) if current_price else None,
                'currency': info.get('currency', 'USD'),
                'exchange': info.get('exchange', 'NYSE'),
                'adjustments_applied': False  # yfinance handles splits automatically
            }
            
            return stock_info
            
        except Exception as e:
            logger.error(f"Error fetching stock info for {symbol}: {str(e)}")
            return {
                'longName': symbol,
                'current_price': None,
                'adjustments_applied': False
            }
    
    def get_current_price(self, symbol: str) -> Optional[float]:
        """
        Gets latest price
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Current price or None
        """
        if not YFINANCE_AVAILABLE:
            return None
        
        try:
            self._rate_limit()
            ticker = yf.Ticker(symbol)
            data = ticker.history(period='1d', interval='1m')
            
            if not data.empty:
                return float(data['Close'].iloc[-1])
            
            # Fallback to info
            info = ticker.info
            return info.get('currentPrice') or info.get('regularMarketPrice')
            
        except Exception as e:
            logger.error(f"Error fetching current price for {symbol}: {str(e)}")
            return None

