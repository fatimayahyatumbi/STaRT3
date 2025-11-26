"""
Alpaca Paper Trading API Client
"""
import requests
import logging
from typing import Dict, Optional, List
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class AlpacaClient:
    """Client for Alpaca Paper Trading API"""
    
    def __init__(self):
        self.api_key = os.getenv('ALPACA_API_KEY', '')
        self.api_secret = os.getenv('ALPACA_API_SECRET', '')
        self.base_url = 'https://paper-api.alpaca.markets'  # Paper trading endpoint
        self.headers = {
            'APCA-API-KEY-ID': self.api_key,
            'APCA-API-SECRET-KEY': self.api_secret
        }
        self.enabled = bool(self.api_key and self.api_secret)
    
    def is_enabled(self) -> bool:
        """Check if Alpaca is configured"""
        return self.enabled
    
    def get_account(self) -> Optional[Dict]:
        """Get account information"""
        if not self.enabled:
            return None
        
        try:
            response = requests.get(
                f'{self.base_url}/v2/account',
                headers=self.headers,
                timeout=5
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching Alpaca account: {str(e)}")
            return None
    
    def place_order(self, symbol: str, qty: int, side: str, order_type: str = 'market', 
                   limit_price: Optional[float] = None, stop_price: Optional[float] = None) -> Optional[Dict]:
        """
        Place an order
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            qty: Quantity of shares
            side: 'buy' or 'sell'
            order_type: 'market', 'limit', 'stop', 'stop_limit'
            limit_price: Required for limit orders
            stop_price: Required for stop orders
        
        Returns:
            Order response dict or None
        """
        if not self.enabled:
            return {'error': 'Alpaca not configured'}
        
        try:
            order_data = {
                'symbol': symbol.upper(),
                'qty': qty,
                'side': side.lower(),
                'type': order_type.lower(),
                'time_in_force': 'day'
            }
            
            if order_type.lower() == 'limit' and limit_price:
                order_data['limit_price'] = str(limit_price)
            
            if order_type.lower() in ['stop', 'stop_limit'] and stop_price:
                order_data['stop_price'] = str(stop_price)
            
            if order_type.lower() == 'stop_limit' and limit_price:
                order_data['limit_price'] = str(limit_price)
            
            response = requests.post(
                f'{self.base_url}/v2/orders',
                headers=self.headers,
                json=order_data,
                timeout=10
            )
            response.raise_for_status()
            
            order = response.json()
            logger.info(f"Alpaca order placed: {order.get('id')} - {side} {qty} {symbol}")
            return order
            
        except requests.exceptions.HTTPError as e:
            error_msg = e.response.json() if e.response else {'message': str(e)}
            logger.error(f"Alpaca order error: {error_msg}")
            return {'error': error_msg.get('message', str(e))}
        except Exception as e:
            logger.error(f"Error placing Alpaca order: {str(e)}")
            return {'error': str(e)}
    
    def get_order(self, order_id: str) -> Optional[Dict]:
        """Get order status by ID"""
        if not self.enabled:
            return None
        
        try:
            response = requests.get(
                f'{self.base_url}/v2/orders/{order_id}',
                headers=self.headers,
                timeout=5
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching Alpaca order: {str(e)}")
            return None
    
    def get_orders(self, status: str = 'all', limit: int = 50) -> List[Dict]:
        """Get list of orders"""
        if not self.enabled:
            return []
        
        try:
            params = {'status': status, 'limit': limit}
            response = requests.get(
                f'{self.base_url}/v2/orders',
                headers=self.headers,
                params=params,
                timeout=5
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching Alpaca orders: {str(e)}")
            return []
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        if not self.enabled:
            return False
        
        try:
            response = requests.delete(
                f'{self.base_url}/v2/orders/{order_id}',
                headers=self.headers,
                timeout=5
            )
            response.raise_for_status()
            logger.info(f"Alpaca order cancelled: {order_id}")
            return True
        except Exception as e:
            logger.error(f"Error cancelling Alpaca order: {str(e)}")
            return False
    
    def get_positions(self) -> List[Dict]:
        """Get current positions"""
        if not self.enabled:
            return []
        
        try:
            response = requests.get(
                f'{self.base_url}/v2/positions',
                headers=self.headers,
                timeout=5
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching Alpaca positions: {str(e)}")
            return []
    
    def get_latest_quote(self, symbol: str) -> Optional[Dict]:
        """Get latest quote for a symbol"""
        if not self.enabled:
            return None
        
        try:
            response = requests.get(
                f'{self.base_url}/v2/stocks/{symbol.upper()}/quotes/latest',
                headers=self.headers,
                timeout=5
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching Alpaca quote: {str(e)}")
            return None


