"""
Order Manager - Handles order execution and logging
"""
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
from enum import Enum
import redis
import config

logger = logging.getLogger(__name__)


class OrderStatus(Enum):
    PENDING = 'pending'
    SUBMITTED = 'submitted'
    FILLED = 'filled'
    PARTIALLY_FILLED = 'partially_filled'
    CANCELLED = 'cancelled'
    REJECTED = 'rejected'
    EXPIRED = 'expired'


class OrderManager:
    """Manages order execution and logging"""
    
    def __init__(self, alpaca_client=None, binance_client=None):
        self.alpaca = alpaca_client
        self.binance = binance_client
        self.redis_client = None
        
        try:
            self.redis_client = redis.Redis(
                host=config.REDIS_HOST,
                port=config.REDIS_PORT,
                db=config.REDIS_DB,
                password=config.REDIS_PASSWORD,
                decode_responses=True
            )
            self.redis_client.ping()
        except Exception as e:
            logger.warning(f"Redis not available for order logging: {str(e)}")
    
    def execute_order(self, symbol: str, side: str, order_type: str, quantity: float,
                     price: Optional[float] = None, exchange: str = 'alpaca') -> Dict:
        """
        Execute an order
        
        Args:
            symbol: Trading symbol
            side: 'buy' or 'sell'
            order_type: 'market' or 'limit'
            quantity: Order quantity
            price: Limit price (required for limit orders)
            exchange: 'alpaca' (NYSE) or 'binance' (crypto)
        
        Returns:
            Order result dict
        """
        try:
            # Execute on appropriate exchange
            if exchange.lower() == 'alpaca':
                if not self.alpaca or not self.alpaca.is_enabled():
                    return {'error': 'Alpaca not configured'}
                
                result = self.alpaca.place_order(
                    symbol=symbol,
                    qty=int(quantity),
                    side=side,
                    order_type=order_type,
                    limit_price=price
                )
            elif exchange.lower() == 'binance':
                if not self.binance or not self.binance.is_enabled():
                    return {'error': 'Binance not configured'}
                
                # Convert to Binance format
                binance_symbol = self._convert_to_binance_symbol(symbol)
                if not binance_symbol:
                    return {'error': f'Invalid symbol for Binance: {symbol}'}
                
                result = self.binance.place_order(
                    symbol=binance_symbol,
                    side=side.upper(),
                    order_type=order_type.upper(),
                    quantity=quantity,
                    price=price
                )
            else:
                return {'error': f'Unknown exchange: {exchange}'}
            
            # Log order
            if result and 'error' not in result:
                order_log = self._create_order_log(symbol, side, order_type, quantity, price, exchange, result)
                self._save_order_log(order_log)
                return {'success': True, 'order': order_log, 'raw_response': result}
            else:
                return {'success': False, 'error': result.get('error', 'Unknown error')}
                
        except Exception as e:
            logger.error(f"Error executing order: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def convert_to_binance_symbol(self, symbol: str) -> Optional[str]:
        """Convert stock symbol to Binance trading pair"""
        # Common mappings
        crypto_map = {
            'BTC': 'BTCUSDT',
            'ETH': 'ETHUSDT',
            'BNB': 'BNBUSDT',
            'ADA': 'ADAUSDT',
            'SOL': 'SOLUSDT',
            'DOGE': 'DOGEUSDT'
        }
        
        symbol_upper = symbol.upper()
        if symbol_upper in crypto_map:
            return crypto_map[symbol_upper]
        
        # Try appending USDT
        return f'{symbol_upper}USDT'
    
    def _create_order_log(self, symbol: str, side: str, order_type: str, quantity: float,
                          price: Optional[float], exchange: str, api_response: Dict) -> Dict:
        """Create order log entry"""
        order_id = api_response.get('id') or api_response.get('orderId') or api_response.get('client_order_id', '')
        
        return {
            'order_id': str(order_id),
            'symbol': symbol.upper(),
            'side': side.upper(),
            'order_type': order_type.upper(),
            'quantity': quantity,
            'price': price,
            'exchange': exchange.lower(),
            'status': OrderStatus.SUBMITTED.value,
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'filled_qty': 0,
            'filled_price': None,
            'api_response': api_response
        }
    
    def _save_order_log(self, order_log: Dict):
        """Save order log to Redis"""
        if not self.redis_client:
            return
        
        try:
            # Save individual order
            order_key = f"order:{order_log['order_id']}"
            self.redis_client.setex(
                order_key,
                86400 * 30,  # 30 days TTL
                json.dumps(order_log)
            )
            
            # Add to order list
            orders_list_key = 'orders:list'
            self.redis_client.lpush(orders_list_key, order_log['order_id'])
            self.redis_client.ltrim(orders_list_key, 0, 999)  # Keep last 1000 orders
            
            logger.info(f"Order logged: {order_log['order_id']}")
        except Exception as e:
            logger.error(f"Error saving order log: {str(e)}")
    
    def get_order_logs(self, limit: int = 50) -> List[Dict]:
        """Get recent order logs"""
        if not self.redis_client:
            return []
        
        try:
            orders_list_key = 'orders:list'
            order_ids = self.redis_client.lrange(orders_list_key, 0, limit - 1)
            
            orders = []
            for order_id in order_ids:
                order_key = f"order:{order_id}"
                order_data = self.redis_client.get(order_key)
                if order_data:
                    orders.append(json.loads(order_data))
            
            # Sort by timestamp (newest first)
            orders.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
            return orders
        except Exception as e:
            logger.error(f"Error fetching order logs: {str(e)}")
            return []
    
    def get_order_log(self, order_id: str) -> Optional[Dict]:
        """Get specific order log"""
        if not self.redis_client:
            return None
        
        try:
            order_key = f"order:{order_id}"
            order_data = self.redis_client.get(order_key)
            if order_data:
                return json.loads(order_data)
        except Exception as e:
            logger.error(f"Error fetching order log: {str(e)}")
        
        return None
    
    def update_order_status(self, order_id: str, status: str, filled_qty: float = None, 
                          filled_price: float = None):
        """Update order status"""
        order_log = self.get_order_log(order_id)
        if not order_log:
            return
        
        order_log['status'] = status
        if filled_qty is not None:
            order_log['filled_qty'] = filled_qty
        if filled_price is not None:
            order_log['filled_price'] = filled_price
        order_log['updated_at'] = datetime.utcnow().isoformat() + 'Z'
        
        self._save_order_log(order_log)

