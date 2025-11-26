"""
Cache Manager - Redis-based caching for precomputed analyses
"""
import redis
import json
import pickle
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import logging
import config

logger = logging.getLogger(__name__)


class CacheManager:
    """Manages Redis cache for stock analyses"""
    
    def __init__(self):
        try:
            self.redis_client = redis.Redis(
                host=config.REDIS_HOST,
                port=config.REDIS_PORT,
                db=config.REDIS_DB,
                password=config.REDIS_PASSWORD,
                decode_responses=False  # We'll use pickle for complex objects
            )
            # Test connection
            self.redis_client.ping()
            logger.info("Redis connection established")
        except Exception as e:
            logger.error(f"Redis connection failed: {str(e)}")
            self.redis_client = None
    
    def _make_key(self, prefix: str, symbol: str, suffix: str = '') -> str:
        """Create cache key"""
        key = f"{prefix}:{symbol}"
        if suffix:
            key += f":{suffix}"
        return key
    
    def get_analysis(self, symbol: str) -> Optional[Dict]:
        """Get cached full analysis"""
        if not self.redis_client:
            return None
        
        try:
            key = self._make_key('analysis', symbol)
            data = self.redis_client.get(key)
            if data:
                return pickle.loads(data)
        except Exception as e:
            logger.error(f"Error getting cached analysis for {symbol}: {str(e)}")
        
        return None
    
    def set_analysis(self, symbol: str, analysis: Dict, ttl: int = None):
        """Cache full analysis"""
        if not self.redis_client:
            return
        
        try:
            key = self._make_key('analysis', symbol)
            ttl = ttl or config.CACHE_TTL_ANALYSIS
            data = pickle.dumps(analysis)
            self.redis_client.setex(key, ttl, data)
            logger.debug(f"Cached analysis for {symbol} (TTL: {ttl}s)")
        except Exception as e:
            logger.error(f"Error caching analysis for {symbol}: {str(e)}")
    
    def get_indicators(self, symbol: str) -> Optional[Dict]:
        """Get cached indicators"""
        if not self.redis_client:
            return None
        
        try:
            key = self._make_key('indicators', symbol)
            data = self.redis_client.get(key)
            if data:
                return pickle.loads(data)
        except Exception as e:
            logger.error(f"Error getting cached indicators for {symbol}: {str(e)}")
        
        return None
    
    def set_indicators(self, symbol: str, indicators: Dict, ttl: int = None):
        """Cache indicators"""
        if not self.redis_client:
            return
        
        try:
            key = self._make_key('indicators', symbol)
            ttl = ttl or config.CACHE_TTL_ANALYSIS
            data = pickle.dumps(indicators)
            self.redis_client.setex(key, ttl, data)
        except Exception as e:
            logger.error(f"Error caching indicators for {symbol}: {str(e)}")
    
    def get_patterns(self, symbol: str) -> Optional[Dict]:
        """Get cached patterns"""
        if not self.redis_client:
            return None
        
        try:
            key = self._make_key('patterns', symbol)
            data = self.redis_client.get(key)
            if data:
                return pickle.loads(data)
        except Exception as e:
            logger.error(f"Error getting cached patterns for {symbol}: {str(e)}")
        
        return None
    
    def set_patterns(self, symbol: str, patterns: Dict, ttl: int = None):
        """Cache patterns"""
        if not self.redis_client:
            return
        
        try:
            key = self._make_key('patterns', symbol)
            ttl = ttl or config.CACHE_TTL_PATTERNS
            data = pickle.dumps(patterns)
            self.redis_client.setex(key, ttl, data)
        except Exception as e:
            logger.error(f"Error caching patterns for {symbol}: {str(e)}")
    
    def get_stock_data(self, symbol: str, period: str = '1y') -> Optional[Any]:
        """Get cached stock data"""
        if not self.redis_client:
            return None
        
        try:
            key = self._make_key('stock_data', symbol, period)
            data = self.redis_client.get(key)
            if data:
                import pandas as pd
                return pickle.loads(data)
        except Exception as e:
            logger.error(f"Error getting cached stock data for {symbol}: {str(e)}")
        
        return None
    
    def set_stock_data(self, symbol: str, data: Any, period: str = '1y', ttl: int = None):
        """Cache stock data"""
        if not self.redis_client:
            return
        
        try:
            key = self._make_key('stock_data', symbol, period)
            ttl = ttl or config.CACHE_TTL_KLINES
            data_pickled = pickle.dumps(data)
            self.redis_client.setex(key, ttl, data_pickled)
        except Exception as e:
            logger.error(f"Error caching stock data for {symbol}: {str(e)}")
    
    def invalidate_symbol(self, symbol: str):
        """Invalidate all cache entries for a symbol"""
        if not self.redis_client:
            return
        
        try:
            patterns = [
                self._make_key('analysis', symbol),
                self._make_key('indicators', symbol),
                self._make_key('patterns', symbol),
                self._make_key('stock_data', symbol, '*')
            ]
            
            for pattern in patterns:
                if '*' in pattern:
                    # Use SCAN for pattern matching
                    cursor = 0
                    while True:
                        cursor, keys = self.redis_client.scan(cursor, match=pattern, count=100)
                        if keys:
                            self.redis_client.delete(*keys)
                        if cursor == 0:
                            break
                else:
                    self.redis_client.delete(pattern)
            
            logger.info(f"Invalidated cache for {symbol}")
        except Exception as e:
            logger.error(f"Error invalidating cache for {symbol}: {str(e)}")
    
    def get_cache_stats(self) -> Dict:
        """Get cache statistics"""
        if not self.redis_client:
            return {'error': 'Redis not connected'}
        
        try:
            info = self.redis_client.info('memory')
            return {
                'connected': True,
                'used_memory': info.get('used_memory_human', 'N/A'),
                'keyspace': self.redis_client.dbsize()
            }
        except Exception as e:
            logger.error(f"Error getting cache stats: {str(e)}")
            return {'error': str(e)}


