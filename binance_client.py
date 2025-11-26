"""
Binance Testnet API Client
"""
import requests
import hmac
import hashlib
import time
import logging
from typing import Dict, Optional, List
from urllib.parse import urlencode
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class BinanceClient:
    """Client for Binance Testnet API"""
    
    def __init__(self):
        self.api_key = os.getenv('BINANCE_API_KEY', '')
        self.api_secret = os.getenv('BINANCE_API_SECRET', '')
        self.base_url = 'https://testnet.binance.vision'  # Testnet endpoint
        self.ws_base_url = 'wss://testnet.binance.vision/ws'
        self.enabled = bool(self.api_key and self.api_secret)
    
    def is_enabled(self) -> bool:
        """Check if Binance is configured"""
        return self.enabled
    
    def _sign_request(self, params: Dict) -> str:
        """Sign request with API secret"""
        query_string = urlencode(params)
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
    
    def _make_request(self, method: str, endpoint: str, params: Dict = None, signed: bool = False) -> Optional[Dict]:
        """Make API request"""
        if not self.enabled:
            return None
        
        try:
            url = f'{self.base_url}{endpoint}'
            headers = {'X-MBX-APIKEY': self.api_key}
            
            if params is None:
                params = {}
            
            if signed:
                params['timestamp'] = int(time.time() * 1000)
                params['signature'] = self._sign_request(params)
            
            if method.upper() == 'GET':
                response = requests.get(url, params=params, headers=headers, timeout=5)
            elif method.upper() == 'POST':
                response = requests.post(url, params=params, headers=headers, timeout=5)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, params=params, headers=headers, timeout=5)
            else:
                return None
            
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Binance API error: {str(e)}")
            return None
    
    def get_account(self) -> Optional[Dict]:
        """Get account information"""
        return self._make_request('GET', '/api/v3/account', signed=True)
    
    def place_order(self, symbol: str, side: str, order_type: str, quantity: float,
                   price: Optional[float] = None, stop_price: Optional[float] = None) -> Optional[Dict]:
        """
        Place an order
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            order_type: 'MARKET', 'LIMIT', 'STOP_LOSS', 'STOP_LOSS_LIMIT'
            quantity: Order quantity
            price: Limit price (required for LIMIT orders)
            stop_price: Stop price (required for STOP orders)
        
        Returns:
            Order response dict or None
        """
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': order_type.upper(),
            'quantity': quantity,
            'timeInForce': 'GTC'  # Good Till Cancel
        }
        
        if order_type.upper() == 'LIMIT' and price:
            params['price'] = price
        
        if order_type.upper() in ['STOP_LOSS', 'STOP_LOSS_LIMIT'] and stop_price:
            params['stopPrice'] = stop_price
        
        if order_type.upper() == 'STOP_LOSS_LIMIT' and price:
            params['price'] = price
        
        result = self._make_request('POST', '/api/v3/order', params, signed=True)
        if result:
            logger.info(f"Binance order placed: {result.get('orderId')} - {side} {quantity} {symbol}")
        return result
    
    def get_order(self, symbol: str, order_id: int) -> Optional[Dict]:
        """Get order status"""
        params = {
            'symbol': symbol.upper(),
            'orderId': order_id
        }
        return self._make_request('GET', '/api/v3/order', params, signed=True)
    
    def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict]:
        """Get open orders"""
        params = {}
        if symbol:
            params['symbol'] = symbol.upper()
        result = self._make_request('GET', '/api/v3/openOrders', params, signed=True)
        return result if result else []
    
    def cancel_order(self, symbol: str, order_id: int) -> Optional[Dict]:
        """Cancel an order"""
        params = {
            'symbol': symbol.upper(),
            'orderId': order_id
        }
        return self._make_request('DELETE', '/api/v3/order', params, signed=True)
    
    def get_ticker_price(self, symbol: str) -> Optional[Dict]:
        """Get current price"""
        params = {'symbol': symbol.upper()}
        return self._make_request('GET', '/api/v3/ticker/price', params)
    
    def get_order_book(self, symbol: str, limit: int = 20) -> Optional[Dict]:
        """Get order book"""
        params = {
            'symbol': symbol.upper(),
            'limit': limit
        }
        return self._make_request('GET', '/api/v3/depth', params)
    
    def get_24h_ticker(self, symbol: str) -> Optional[Dict]:
        """Get 24h ticker statistics"""
        params = {'symbol': symbol.upper()}
        return self._make_request('GET', '/api/v3/ticker/24hr', params)


