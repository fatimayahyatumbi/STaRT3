import React, { useState, useEffect } from 'react';
import './OrderBook.css';
import { API_URL } from '../config';

function OrderBook({ symbol, exchange = 'alpaca' }) {
  const [orderbook, setOrderbook] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!symbol) return;

    const fetchOrderBook = async () => {
      setLoading(true);
      setError(null);
      
      try {
        const response = await fetch(`${API_URL}/api/trade/orderbook/${symbol}?exchange=${exchange}&limit=10`);
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`);
        }
        const data = await response.json();
        
        if (data.ok) {
          setOrderbook(data);
        } else {
          setError(data.error || 'Failed to fetch order book');
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchOrderBook();
    const interval = setInterval(fetchOrderBook, 2000); // Update every 2 seconds
    
    return () => clearInterval(interval);
  }, [symbol, exchange]);

  if (loading && !orderbook) {
    return (
      <div className="orderbook">
        <div className="orderbook-loading">Loading order book...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="orderbook">
        <div className="orderbook-error">{error}</div>
      </div>
    );
  }

  if (!orderbook) {
    return (
      <div className="orderbook">
        <div className="orderbook-empty">No order book data</div>
      </div>
    );
  }

  const bids = orderbook.bids || [];
  const asks = orderbook.asks || [];

  return (
    <div className="orderbook">
      <div className="orderbook-header">
        <h4>Order Book</h4>
        <span className="exchange-badge">{orderbook.exchange.toUpperCase()}</span>
      </div>
      
      <div className="orderbook-content">
        <div className="orderbook-side">
          <div className="side-header asks">Asks (Sell)</div>
          <div className="order-list">
            {asks.slice(0, 10).reverse().map((ask, idx) => (
              <div key={idx} className="order-row ask">
                <span className="price">{parseFloat(ask[0]).toFixed(2)}</span>
                <span className="quantity">{parseFloat(ask[1]).toFixed(4)}</span>
              </div>
            ))}
          </div>
        </div>

        {orderbook.last_price && (
          <div className="orderbook-spread">
            <div className="last-price">${parseFloat(orderbook.last_price).toFixed(2)}</div>
            {bids.length > 0 && asks.length > 0 && (
              <div className="spread">
                Spread: ${(parseFloat(asks[0][0]) - parseFloat(bids[0][0])).toFixed(2)}
              </div>
            )}
          </div>
        )}

        <div className="orderbook-side">
          <div className="side-header bids">Bids (Buy)</div>
          <div className="order-list">
            {bids.slice(0, 10).map((bid, idx) => (
              <div key={idx} className="order-row bid">
                <span className="price">{parseFloat(bid[0]).toFixed(2)}</span>
                <span className="quantity">{parseFloat(bid[1]).toFixed(4)}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default OrderBook;

