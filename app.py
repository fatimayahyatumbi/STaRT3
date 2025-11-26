"""
Flask Application - Optimized API endpoints with caching
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
import logging
from datetime import datetime
from typing import Dict, Optional
import config

from data_fetcher import NYSEDataFetcher
from technical_analysis import TechnicalAnalyzer
from pattern_recognition import PatternRecognizer
from recommendation_engine import RecommendationEngine
from cache_manager import CacheManager
from ml_model import SignalMLModel
from precompute_worker import PrecomputeWorker
from alpaca_client import AlpacaClient
from binance_client import BinanceClient
from order_manager import OrderManager

# Setup logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize components
data_fetcher = NYSEDataFetcher()
technical_analyzer = TechnicalAnalyzer()
pattern_recognizer = PatternRecognizer()
cache_manager = CacheManager()

# Initialize ML model (optional)
ml_model = None
if config.ML_ENABLED:
    try:
        ml_model = SignalMLModel()
        logger.info("ML model loaded")
    except Exception as e:
        logger.warning(f"ML model not available: {str(e)}")

recommendation_engine = RecommendationEngine(ml_model=ml_model)
precompute_worker = PrecomputeWorker(ml_model=ml_model)

# Initialize trading clients
alpaca_client = AlpacaClient()
binance_client = BinanceClient()
order_manager = OrderManager(alpaca_client=alpaca_client, binance_client=binance_client)


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    cache_stats = cache_manager.get_cache_stats()
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'cache': cache_stats,
        'ml_enabled': config.ML_ENABLED and ml_model is not None
    })


@app.route('/api/stock/<symbol>', methods=['GET'])
def get_stock_analysis(symbol: str):
    """
    Get complete stock analysis (optimized - reads from cache when possible)
    
    Query params:
        period: 1d, 1w, 1m, 3m, 6m, 1y (default: 1y)
        deep: true/false - run full pattern detection (default: false for speed)
        force_refresh: true/false - bypass cache (default: false)
    """
    try:
        symbol = symbol.upper()
        period = request.args.get('period', '1y')
        deep_patterns = request.args.get('deep', 'false').lower() == 'true'
        force_refresh = request.args.get('force_refresh', 'false').lower() == 'true'
        
        start_time = datetime.utcnow()
        
        # Try to get from cache first (unless force_refresh)
        if not force_refresh:
            cached_analysis = cache_manager.get_analysis(symbol)
            if cached_analysis:
                logger.info(f"Serving {symbol} from cache")
                # Light recomputation: update last candle only
                cached_analysis = _update_last_candle(cached_analysis, symbol)
                return jsonify(cached_analysis)
        
        # Cache miss or force refresh - compute analysis
        logger.info(f"Computing analysis for {symbol} (deep={deep_patterns})")
        
        # 1. Fetch data
        stock_data = cache_manager.get_stock_data(symbol, period)
        if stock_data is None or force_refresh:
            stock_data = data_fetcher.get_stock_data(symbol, period)
            if stock_data is None:
                return jsonify({
                    'ok': False,
                    'error_code': 'DATA_UNAVAILABLE',
                    'message': f'Unable to fetch data for {symbol}',
                    'symbol': symbol,
                    'timestamp': datetime.utcnow().isoformat() + 'Z'
                }), 404
            cache_manager.set_stock_data(symbol, stock_data, period)
        
        stock_info = data_fetcher.get_stock_info(symbol)
        
        # 2. Technical analysis (fast, always compute)
        indicators = technical_analyzer.calculate_all_indicators(stock_data)
        if not indicators:
            return jsonify({
                'ok': False,
                'error_code': 'INSUFFICIENT_DATA',
                'message': f'Insufficient data for {symbol}',
                'symbol': symbol
            }), 400
        
        # Cache indicators
        cache_manager.set_indicators(symbol, indicators)
        
        # 3. Pattern recognition (only if deep=true or popular symbol)
        patterns = None
        if deep_patterns or symbol in config.PRECOMPUTE_POPULAR_SYMBOLS:
            patterns = cache_manager.get_patterns(symbol)
            if patterns is None or force_refresh:
                patterns = pattern_recognizer.get_all_patterns(stock_data, max_time=20.0)
                if patterns:
                    cache_manager.set_patterns(symbol, patterns)
        else:
            # Light pattern detection (hammers only for speed)
            patterns = {'hammers': pattern_recognizer._detect_hammers(stock_data),
                       'elliott_impulses': [],
                       'abc_corrections': [],
                       'smart_money': []}
        
        if not patterns:
            patterns = {'hammers': [], 'elliott_impulses': [], 'abc_corrections': [], 'smart_money': []}
        
        # 4. News sentiment (disabled)
        news_sentiment = {
            'total_articles': 0,
            'news_disabled_reason': 'External news APIs disabled'
        }
        
        # 5. Price action
        price_action = indicators.get('price_action', {})
        
        # 6. Recommendation
        recommendation = recommendation_engine.generate_recommendation(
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
            'processing_time_ms': (datetime.utcnow() - start_time).total_seconds() * 1000
        }
        
        # Convert numpy types to native Python types for JSON serialization
        analysis = _convert_numpy_types(analysis)
        
        # Cache full analysis
        cache_manager.set_analysis(symbol, analysis)
        
        return jsonify(analysis)
        
    except Exception as e:
        logger.error(f"Error in get_stock_analysis: {str(e)}")
        return jsonify({
            'ok': False,
            'error_code': 'INTERNAL_ERROR',
            'message': str(e),
            'symbol': symbol
        }), 500


def _convert_numpy_types(obj):
    """Recursively convert numpy types to native Python types for JSON serialization"""
    import numpy as np
    
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    elif isinstance(obj, dict):
        return {key: _convert_numpy_types(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [_convert_numpy_types(item) for item in obj]
    elif isinstance(obj, tuple):
        return tuple(_convert_numpy_types(item) for item in obj)
    else:
        return obj


def _update_last_candle(cached_analysis: Dict, symbol: str) -> Dict:
    """Light recomputation: update only the last candle"""
    try:
        # Get latest price
        current_price = data_fetcher.get_current_price(symbol)
        if current_price:
            # Update price action
            if 'indicators' in cached_analysis and 'price_action' in cached_analysis['indicators']:
                cached_analysis['indicators']['price_action']['current_price'] = current_price
                cached_analysis['current_price'] = current_price
                cached_analysis['stock_info']['current_price'] = current_price
            
            # Update recommendation if price changed significantly (>1%)
            if 'recommendation' in cached_analysis:
                old_price = cached_analysis.get('current_price', current_price)
                if old_price and abs(current_price - old_price) / old_price > 0.01:
                    # Recompute recommendation with updated price
                    # (This is still fast - just scoring, no heavy analysis)
                    pass  # Could add light recomputation here
        
        cached_analysis['as_of'] = datetime.utcnow().isoformat() + 'Z'
        return cached_analysis
    except Exception as e:
        logger.debug(f"Error updating last candle: {str(e)}")
        return cached_analysis


@app.route('/api/recommendation/<symbol>', methods=['GET'])
def get_recommendation_only(symbol: str):
    """Get only recommendation (faster endpoint)"""
    try:
        symbol = symbol.upper()
        cached_analysis = cache_manager.get_analysis(symbol)
        
        if cached_analysis and 'recommendation' in cached_analysis:
            return jsonify({
                'ok': True,
                'symbol': symbol,
                'recommendation': cached_analysis['recommendation'],
                'current_price': cached_analysis.get('current_price'),
                'as_of': cached_analysis.get('as_of')
            })
        
        # Fallback: get current price only (lightweight)
        try:
            current_price = data_fetcher.get_current_price(symbol)
            return jsonify({
                'ok': True,
                'symbol': symbol,
                'recommendation': {
                    'recommendation': 'HOLD',
                    'confidence': 0,
                    'current_price': current_price
                },
                'current_price': current_price,
                'as_of': datetime.utcnow().isoformat() + 'Z'
            })
        except Exception as e:
            logger.debug(f"Error getting price for {symbol}: {str(e)}")
            return jsonify({
                'ok': False,
                'error_code': 'DATA_UNAVAILABLE',
                'message': f'Unable to fetch data for {symbol}'
            }), 404
        
    except Exception as e:
        logger.error(f"Error in get_recommendation_only: {str(e)}")
        return jsonify({
            'ok': False,
            'error_code': 'INTERNAL_ERROR',
            'message': str(e)
        }), 500


@app.route('/api/backtest', methods=['POST'])
def backtest():
    """
    Backtest endpoint for ML training data collection
    
    Request body:
        {
            "symbol": "AAPL",
            "from": "2024-01-01",
            "to": "2024-12-31"
        }
    """
    try:
        data = request.get_json()
        symbol = data.get('symbol', '').upper()
        from_date = data.get('from')
        to_date = data.get('to')
        
        if not symbol or not from_date or not to_date:
            return jsonify({
                'ok': False,
                'error': 'Missing required fields: symbol, from, to'
            }), 400
        
        # Fetch historical data
        stock_data = data_fetcher.get_stock_data(symbol, '1y')
        if stock_data is None:
            return jsonify({
                'ok': False,
                'error': f'No data available for {symbol}'
            }), 404
        
        # Filter by date range
        import pandas as pd
        stock_data['date'] = pd.to_datetime(stock_data['date'])
        mask = (stock_data['date'] >= from_date) & (stock_data['date'] <= to_date)
        stock_data = stock_data[mask]
        
        if len(stock_data) < 20:
            return jsonify({
                'ok': False,
                'error': 'Insufficient data for backtest period'
            }), 400
        
        # Run backtest (bar-by-bar)
        results = _run_backtest(symbol, stock_data)
        
        return jsonify({
            'ok': True,
            'symbol': symbol,
            'period': {'from': from_date, 'to': to_date},
            'results': results
        })
        
    except Exception as e:
        logger.error(f"Error in backtest: {str(e)}")
        return jsonify({
            'ok': False,
            'error': str(e)
        }), 500


def _run_backtest(symbol: str, stock_data) -> Dict:
    """Run bar-by-bar backtest"""
    import pandas as pd
    import numpy as np
    
    signals = []
    
    # Process each bar (with lookback window)
    for i in range(50, len(stock_data)):
        try:
            # Get data up to current bar (no look-ahead)
            df_window = stock_data.iloc[:i+1].copy()
            
            # Calculate indicators
            indicators = technical_analyzer.calculate_all_indicators(df_window)
            if not indicators:
                continue
            
            # Light pattern detection
            patterns = {'hammers': pattern_recognizer._detect_hammers(df_window),
                        'elliott_impulses': [],
                        'abc_corrections': [],
                        'smart_money': []}
            
            # News (disabled)
            news_sentiment = {'total_articles': 0}
            
            # Price action
            price_action = indicators.get('price_action', {})
            stock_info = {'shortName': symbol}
            
            # Generate recommendation
            recommendation = recommendation_engine.generate_recommendation(
                indicators, patterns, news_sentiment, price_action, stock_info
            )
            
            rec = recommendation.get('recommendation')
            if rec in ['BUY', 'STRONG_BUY']:
                entry_price = price_action.get('current_price')
                entry_date = df_window.iloc[-1]['date']
                
                # Find exit (next SELL signal or end of period)
                exit_price = None
                exit_date = None
                holding_days = 0
                
                for j in range(i + 1, min(i + 30, len(stock_data))):  # Max 30 day hold
                    df_exit = stock_data.iloc[:j+1].copy()
                    indicators_exit = technical_analyzer.calculate_all_indicators(df_exit)
                    if not indicators_exit:
                        continue
                    
                    patterns_exit = {'hammers': [], 'elliott_impulses': [], 'abc_corrections': [], 'smart_money': []}
                    price_action_exit = indicators_exit.get('price_action', {})
                    
                    rec_exit = recommendation_engine.generate_recommendation(
                        indicators_exit, patterns_exit, news_sentiment, price_action_exit, stock_info
                    )
                    
                    if rec_exit.get('recommendation') in ['SELL', 'STRONG_SELL', 'HOLD']:
                        exit_price = price_action_exit.get('current_price')
                        exit_date = df_exit.iloc[-1]['date']
                        holding_days = (exit_date - entry_date).days
                        break
                
                if exit_price:
                    return_pct = ((exit_price - entry_price) / entry_price) * 100
                    
                    signals.append({
                        'date': entry_date.isoformat() if hasattr(entry_date, 'isoformat') else str(entry_date),
                        'recommendation': rec,
                        'entry_price': entry_price,
                        'exit_price': exit_price,
                        'return': return_pct / 100,
                        'holding_period_days': holding_days
                    })
        except Exception as e:
            logger.debug(f"Error in backtest bar {i}: {str(e)}")
            continue
    
    # Calculate metrics
    if not signals:
        return {
            'total_signals': 0,
            'win_rate': 0,
            'avg_return': 0,
            'max_drawdown': 0,
            'sharpe_ratio': 0,
            'signals': []
        }
    
    returns = [s['return'] for s in signals]
    wins = [r for r in returns if r > 0]
    
    win_rate = len(wins) / len(returns) if returns else 0
    avg_return = sum(returns) / len(returns) if returns else 0
    
    # Simple Sharpe (assuming risk-free rate = 0)
    sharpe = (avg_return / (np.std(returns) + 1e-10)) * np.sqrt(252) if returns else 0
    
    # Max drawdown
    cumulative = np.cumsum(returns)
    running_max = np.maximum.accumulate(cumulative)
    drawdown = cumulative - running_max
    max_drawdown = float(np.min(drawdown)) if len(drawdown) > 0 else 0
    
    return {
        'total_signals': len(signals),
        'win_rate': round(win_rate, 3),
        'avg_return': round(avg_return, 3),
        'max_drawdown': round(max_drawdown, 3),
        'sharpe_ratio': round(sharpe, 2),
        'signals': signals[:50]  # Limit to first 50
    }


@app.route('/api/precompute/<symbol>', methods=['POST'])
def trigger_precompute(symbol: str):
    """Manually trigger precomputation for a symbol"""
    try:
        symbol = symbol.upper()
        deep = request.args.get('deep', 'true').lower() == 'true'
        
        result = precompute_worker.precompute_symbol(symbol, deep_patterns=deep)
        
        if 'error' in result:
            return jsonify(result), 500
        
        return jsonify({
            'ok': True,
            'symbol': symbol,
            'message': 'Precomputation completed',
            'precomputed_at': datetime.utcnow().isoformat() + 'Z'
        })
    except Exception as e:
        logger.error(f"Error in trigger_precompute: {str(e)}")
        return jsonify({
            'ok': False,
            'error': str(e)
        }), 500


# ==================== Trading Endpoints ====================

@app.route('/api/trade/execute', methods=['POST'])
def execute_trade():
    """
    Execute a trade order
    
    Request body:
    {
        "symbol": "AAPL",
        "side": "buy",
        "order_type": "market",
        "quantity": 10,
        "price": 175.50,  // Optional, required for limit orders
        "exchange": "alpaca"  // "alpaca" or "binance"
    }
    """
    try:
        data = request.get_json()
        
        symbol = data.get('symbol', '').upper()
        side = data.get('side', '').lower()
        order_type = data.get('order_type', 'market').lower()
        quantity = float(data.get('quantity', 0))
        price = data.get('price')
        exchange = data.get('exchange', 'alpaca').lower()
        
        # Validation
        if not symbol:
            return jsonify({'ok': False, 'error': 'Symbol required'}), 400
        
        if side not in ['buy', 'sell']:
            return jsonify({'ok': False, 'error': 'Side must be "buy" or "sell"'}), 400
        
        if order_type not in ['market', 'limit']:
            return jsonify({'ok': False, 'error': 'Order type must be "market" or "limit"'}), 400
        
        if quantity <= 0:
            return jsonify({'ok': False, 'error': 'Quantity must be greater than 0'}), 400
        
        if order_type == 'limit' and not price:
            return jsonify({'ok': False, 'error': 'Price required for limit orders'}), 400
        
        # Execute order
        result = order_manager.execute_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            exchange=exchange
        )
        
        if result.get('success'):
            return jsonify({
                'ok': True,
                'order': result.get('order'),
                'message': 'Order executed successfully'
            })
        else:
            return jsonify({
                'ok': False,
                'error': result.get('error', 'Order execution failed')
            }), 400
            
    except Exception as e:
        logger.error(f"Error executing trade: {str(e)}")
        return jsonify({
            'ok': False,
            'error': str(e)
        }), 500


@app.route('/api/trade/orders', methods=['GET'])
def get_orders():
    """Get order history"""
    try:
        limit = int(request.args.get('limit', 50))
        orders = order_manager.get_order_logs(limit=limit)
        
        return jsonify({
            'ok': True,
            'orders': orders,
            'count': len(orders)
        })
    except Exception as e:
        logger.error(f"Error fetching orders: {str(e)}")
        return jsonify({
            'ok': False,
            'error': str(e)
        }), 500


@app.route('/api/trade/order/<order_id>', methods=['GET'])
def get_order(order_id: str):
    """Get specific order details"""
    try:
        order = order_manager.get_order_log(order_id)
        
        if order:
            return jsonify({
                'ok': True,
                'order': order
            })
        else:
            return jsonify({
                'ok': False,
                'error': 'Order not found'
            }), 404
    except Exception as e:
        logger.error(f"Error fetching order: {str(e)}")
        return jsonify({
            'ok': False,
            'error': str(e)
        }), 500


@app.route('/api/trade/orderbook/<symbol>', methods=['GET'])
def get_orderbook(symbol: str):
    """Get order book for a symbol"""
    try:
        symbol = symbol.upper()
        exchange = request.args.get('exchange', 'alpaca').lower()
        limit = int(request.args.get('limit', 20))
        
        if exchange == 'binance':
            if not binance_client.is_enabled():
                return jsonify({
                    'ok': False,
                    'error': 'Binance not configured'
                }), 400
            
                # Convert symbol for Binance
            binance_symbol = order_manager.convert_to_binance_symbol(symbol)
            if not binance_symbol:
                return jsonify({
                    'ok': False,
                    'error': f'Invalid symbol for Binance: {symbol}'
                }), 400
            
            orderbook = binance_client.get_order_book(binance_symbol, limit=limit)
            
            if orderbook:
                return jsonify({
                    'ok': True,
                    'symbol': symbol,
                    'exchange': 'binance',
                    'bids': orderbook.get('bids', []),
                    'asks': orderbook.get('asks', [])
                })
            else:
                return jsonify({
                    'ok': False,
                    'error': 'Failed to fetch order book'
                }), 500
        else:
            # Alpaca doesn't have order book API, return latest quote or fallback to yfinance
            quote = None
            if alpaca_client.is_enabled():
                quote = alpaca_client.get_latest_quote(symbol)
            
            if quote:
                # Format as simple order book
                bid = quote.get('bp', 0)  # bid price
                ask = quote.get('ap', 0)  # ask price
                
                return jsonify({
                    'ok': True,
                    'symbol': symbol,
                    'exchange': 'alpaca',
                    'bids': [[bid, quote.get('bs', 0)]] if bid else [],
                    'asks': [[ask, quote.get('as', 0)]] if ask else [],
                    'last_price': quote.get('p', 0)
                })
            else:
                # Fallback to yfinance for current price
                current_price = data_fetcher.get_current_price(symbol)
                if current_price:
                    # Create simple order book from current price
                    spread = current_price * 0.001  # 0.1% spread
                    return jsonify({
                        'ok': True,
                        'symbol': symbol,
                        'exchange': 'yfinance',
                        'bids': [[current_price - spread, 1000]],
                        'asks': [[current_price + spread, 1000]],
                        'last_price': current_price
                    })
                else:
                    return jsonify({
                        'ok': False,
                        'error': 'Failed to fetch quote'
                    }), 500
            
    except Exception as e:
        logger.error(f"Error fetching order book: {str(e)}")
        return jsonify({
            'ok': False,
            'error': str(e)
        }), 500


@app.route('/api/trade/price/<symbol>', methods=['GET'])
def get_current_price(symbol: str):
    """Get current price for a symbol"""
    try:
        symbol = symbol.upper()
        exchange = request.args.get('exchange', 'alpaca').lower()
        
        if exchange == 'binance':
            if not binance_client.is_enabled():
                return jsonify({
                    'ok': False,
                    'error': 'Binance not configured'
                }), 400
            
            binance_symbol = order_manager.convert_to_binance_symbol(symbol)
            if not binance_symbol:
                return jsonify({
                    'ok': False,
                    'error': f'Invalid symbol for Binance: {symbol}'
                }), 400
            
            ticker = binance_client.get_ticker_price(binance_symbol)
            
            if ticker:
                return jsonify({
                    'ok': True,
                    'symbol': symbol,
                    'exchange': 'binance',
                    'price': float(ticker.get('price', 0))
                })
            else:
                return jsonify({
                    'ok': False,
                    'error': 'Failed to fetch price'
                }), 500
        else:
            # Alpaca
            if not alpaca_client.is_enabled():
                return jsonify({
                    'ok': False,
                    'error': 'Alpaca not configured'
                }), 400
            
            quote = alpaca_client.get_latest_quote(symbol)
            
            if quote:
                return jsonify({
                    'ok': True,
                    'symbol': symbol,
                    'exchange': 'alpaca',
                    'price': float(quote.get('p', 0)),
                    'bid': float(quote.get('bp', 0)),
                    'ask': float(quote.get('ap', 0))
                })
            else:
                # Fallback to yfinance
                price = data_fetcher.get_current_price(symbol)
                if price:
                    return jsonify({
                        'ok': True,
                        'symbol': symbol,
                        'exchange': 'yfinance',
                        'price': price
                    })
                else:
                    return jsonify({
                        'ok': False,
                        'error': 'Failed to fetch price'
                    }), 500
            
    except Exception as e:
        logger.error(f"Error fetching price: {str(e)}")
        return jsonify({
            'ok': False,
            'error': str(e)
        }), 500


@app.route('/api/smart-money/scan', methods=['GET'])
def scan_smart_money():
    """Scan multiple stocks for Smart Money opportunities and return top 10"""
    try:
        # Get list of popular symbols to scan
        symbols_to_scan = config.PRECOMPUTE_POPULAR_SYMBOLS.copy()
        
        # Also add some additional common symbols
        additional_symbols = ['SPY', 'QQQ', 'DIA', 'AMD', 'INTC', 'NFLX', 'CRM', 'ORCL', 'CSCO', 'AVGO']
        symbols_to_scan.extend([s for s in additional_symbols if s not in symbols_to_scan])
        
        candidates = []
        
        logger.info(f"Scanning {len(symbols_to_scan)} symbols for Smart Money opportunities")
        
        for symbol in symbols_to_scan[:30]:  # Limit to 30 for performance
            try:
                # Get cached patterns or compute quickly
                patterns = cache_manager.get_patterns(symbol)
                
                if patterns is None:
                    # Quick fetch and pattern detection
                    stock_data = data_fetcher.get_stock_data(symbol, '1y')
                    if stock_data is not None and len(stock_data) >= 50:
                        patterns = pattern_recognizer.get_all_patterns(stock_data, max_time=5.0)
                
                if patterns and patterns.get('smart_money'):
                    smart_money = patterns.get('smart_money', [])
                    for sm in smart_money:
                        if sm.get('is_still_opportunity', False):
                            # Get current price
                            current_price = data_fetcher.get_current_price(symbol)
                            if current_price:
                                candidates.append({
                                    'symbol': symbol,
                                    'entry_price': sm.get('entry_price'),
                                    'current_price': current_price,
                                    'confidence': sm.get('confidence', sm.get('score', 0)),
                                    'score': sm.get('score', 0),
                                    'target_price': sm.get('target_price'),
                                    'stop_loss': sm.get('stop_loss'),
                                    'rationale': sm.get('rationale', 'Smart Money entry point')
                                })
            except Exception as e:
                logger.debug(f"Error scanning {symbol}: {str(e)}")
                continue
        
        # Sort by confidence/score and return top 10
        candidates.sort(key=lambda x: x.get('confidence', x.get('score', 0)), reverse=True)
        top_candidates = candidates[:10]
        
        return jsonify({
            'ok': True,
            'candidates': top_candidates,
            'scanned': len(symbols_to_scan),
            'found': len(candidates)
        })
        
    except Exception as e:
        logger.error(f"Error in smart money scan: {str(e)}")
        return jsonify({
            'ok': False,
            'error': str(e)
        }), 500


@app.route('/api/trade/account', methods=['GET'])
def get_account():
    """Get account information"""
    try:
        exchange = request.args.get('exchange', 'alpaca').lower()
        
        if exchange == 'binance':
            if not binance_client.is_enabled():
                return jsonify({
                    'ok': False,
                    'error': 'Binance not configured'
                }), 400
            
            account = binance_client.get_account()
            if account:
                return jsonify({
                    'ok': True,
                    'exchange': 'binance',
                    'account': account
                })
        else:
            if not alpaca_client.is_enabled():
                return jsonify({
                    'ok': False,
                    'error': 'Alpaca not configured'
                }), 400
            
            account = alpaca_client.get_account()
            if account:
                return jsonify({
                    'ok': True,
                    'exchange': 'alpaca',
                    'account': account
                })
        
        return jsonify({
            'ok': False,
            'error': 'Failed to fetch account'
        }), 500
        
    except Exception as e:
        logger.error(f"Error fetching account: {str(e)}")
        return jsonify({
            'ok': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)

