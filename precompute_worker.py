"""
Precomputation Worker - Background job to precompute analyses for popular symbols
"""
import time
import logging
from datetime import datetime
from typing import List, Dict
from data_fetcher import NYSEDataFetcher
from technical_analysis import TechnicalAnalyzer
from pattern_recognition import PatternRecognizer
from recommendation_engine import RecommendationEngine
from cache_manager import CacheManager
import config

logger = logging.getLogger(__name__)


class PrecomputeWorker:
    """Worker that precomputes analyses in the background"""
    
    def __init__(self, ml_model=None):
        self.data_fetcher = NYSEDataFetcher()
        self.technical_analyzer = TechnicalAnalyzer()
        self.pattern_recognizer = PatternRecognizer()
        self.recommendation_engine = RecommendationEngine(ml_model=ml_model)
        self.cache_manager = CacheManager()
        self.symbols = config.PRECOMPUTE_POPULAR_SYMBOLS.copy()
    
    def precompute_symbol(self, symbol: str, period: str = '1y', deep_patterns: bool = False) -> Dict:
        """
        Precompute full analysis for a symbol
        
        Args:
            symbol: Stock symbol
            period: Data period
            deep_patterns: Whether to run full pattern detection (slower)
        
        Returns:
            Analysis dict or error dict
        """
        try:
            start_time = time.time()
            logger.info(f"Precomputing analysis for {symbol}")
            
            # 1. Fetch data
            stock_data = self.cache_manager.get_stock_data(symbol, period)
            if stock_data is None:
                stock_data = self.data_fetcher.get_stock_data(symbol, period)
                if stock_data is None:
                    return {'error': 'Failed to fetch stock data', 'symbol': symbol}
                self.cache_manager.set_stock_data(symbol, stock_data, period)
            
            stock_info = self.data_fetcher.get_stock_info(symbol)
            
            # 2. Technical analysis
            indicators = self.cache_manager.get_indicators(symbol)
            if indicators is None:
                indicators = self.technical_analyzer.calculate_all_indicators(stock_data)
                if indicators:
                    self.cache_manager.set_indicators(symbol, indicators)
            
            if not indicators:
                return {'error': 'Failed to calculate indicators', 'symbol': symbol}
            
            # 3. Pattern recognition (only if deep_patterns or popular symbol)
            patterns = None
            if deep_patterns or symbol in config.PRECOMPUTE_POPULAR_SYMBOLS:
                patterns = self.cache_manager.get_patterns(symbol)
                if patterns is None:
                    patterns = self.pattern_recognizer.get_all_patterns(stock_data, max_time=20.0)
                    if patterns:
                        self.cache_manager.set_patterns(symbol, patterns)
            else:
                # Light pattern detection (hammers only)
                patterns = {'hammers': self.pattern_recognizer._detect_hammers(stock_data)}
            
            if not patterns:
                patterns = {'hammers': [], 'elliott_impulses': [], 'abc_corrections': [], 'smart_money': []}
            
            # 4. News sentiment (placeholder - disabled)
            news_sentiment = {
                'total_articles': 0,
                'news_disabled_reason': 'External news APIs disabled'
            }
            
            # 5. Price action
            price_action = indicators.get('price_action', {})
            
            # 6. Recommendation
            recommendation = self.recommendation_engine.generate_recommendation(
                indicators, patterns, news_sentiment, price_action, stock_info
            )
            
            # 7. Assemble response
            analysis = {
                'ok': True,
                'symbol': symbol,
                'as_of': datetime.utcnow().isoformat() + 'Z',
                'indicators_as_of': datetime.utcnow().isoformat() + 'Z',
                'patterns_as_of': datetime.utcnow().isoformat() + 'Z',
                'stock_info': stock_info,
                'current_price': stock_info.get('current_price'),
                'indicators': indicators,
                'patterns': patterns,
                'news': news_sentiment,
                'recommendation': recommendation,
                'data_points': len(stock_data),
                'precomputed': True
            }
            
            # 8. Cache full analysis
            self.cache_manager.set_analysis(symbol, analysis)
            
            elapsed = time.time() - start_time
            logger.info(f"Precomputed {symbol} in {elapsed:.2f}s")
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error precomputing {symbol}: {str(e)}")
            return {'error': str(e), 'symbol': symbol}
    
    def precompute_batch(self, symbols: List[str] = None, deep_patterns: bool = False) -> Dict:
        """
        Precompute analyses for multiple symbols
        
        Args:
            symbols: List of symbols (defaults to popular symbols)
            deep_patterns: Whether to run full pattern detection
        
        Returns:
            Dict with results
        """
        symbols = symbols or self.symbols
        results = {
            'success': [],
            'errors': [],
            'total': len(symbols),
            'started_at': datetime.utcnow().isoformat() + 'Z'
        }
        
        for symbol in symbols:
            result = self.precompute_symbol(symbol, deep_patterns=deep_patterns)
            if 'error' in result:
                results['errors'].append(result)
            else:
                results['success'].append(symbol)
        
        results['completed_at'] = datetime.utcnow().isoformat() + 'Z'
        results['success_count'] = len(results['success'])
        results['error_count'] = len(results['errors'])
        
        return results
    
    def run_continuous(self, interval_minutes: int = None):
        """
        Run precomputation continuously (for background worker)
        
        Args:
            interval_minutes: Minutes between runs
        """
        interval = interval_minutes or config.PRECOMPUTE_INTERVAL_MINUTES
        
        logger.info(f"Starting continuous precomputation worker (interval: {interval} minutes)")
        
        while True:
            try:
                # Check if market is open (simplified - assume 9:30 AM - 4:00 PM ET)
                now = datetime.now()
                hour = now.hour
                
                # Market hours check (simplified)
                if 9 <= hour < 16:  # 9 AM - 4 PM
                    logger.info("Running precomputation batch...")
                    results = self.precompute_batch(deep_patterns=True)
                    logger.info(f"Precomputation complete: {results['success_count']}/{results['total']} successful")
                else:
                    logger.debug("Market closed, skipping precomputation")
                
                # Sleep until next interval
                time.sleep(interval * 60)
                
            except KeyboardInterrupt:
                logger.info("Precomputation worker stopped")
                break
            except Exception as e:
                logger.error(f"Error in precomputation worker: {str(e)}")
                time.sleep(60)  # Wait 1 minute before retrying


if __name__ == '__main__':
    # Run as standalone worker
    logging.basicConfig(level=logging.INFO)
    worker = PrecomputeWorker()
    worker.run_continuous()


