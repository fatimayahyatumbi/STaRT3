import React, { useState, useEffect } from 'react';
import './OrderHistory.css';
import { API_URL } from '../config';

function OrderHistory() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchOrders();
    const interval = setInterval(fetchOrders, 5000); // Update every 5 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchOrders = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`${API_URL}/api/trade/orders?limit=50`);
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const data = await response.json();
      
      if (data.ok) {
        setOrders(data.orders || []);
      } else {
        setError(data.error || 'Failed to fetch orders');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'filled':
        return '#00ff88';
      case 'partially_filled':
        return '#ffaa00';
      case 'cancelled':
      case 'rejected':
        return '#ff4444';
      case 'submitted':
      case 'pending':
        return '#888888';
      default:
        return '#888888';
    }
  };

  const formatTimestamp = (timestamp) => {
    if (!timestamp) return 'N/A';
    const date = new Date(timestamp);
    return date.toLocaleString();
  };

  if (loading && orders.length === 0) {
    return (
      <div className="order-history">
        <div className="order-history-loading">Loading order history...</div>
      </div>
    );
  }

  return (
    <div className="order-history">
      <div className="order-history-header">
        <h3>Order History</h3>
        <button onClick={fetchOrders} className="refresh-btn">Refresh</button>
      </div>

      {error && (
        <div className="order-history-error">{error}</div>
      )}

      {orders.length === 0 ? (
        <div className="order-history-empty">No orders yet</div>
      ) : (
        <div className="order-history-table">
          <div className="table-header">
            <div className="col-time">Time</div>
            <div className="col-symbol">Symbol</div>
            <div className="col-side">Side</div>
            <div className="col-type">Type</div>
            <div className="col-quantity">Qty</div>
            <div className="col-price">Price</div>
            <div className="col-status">Status</div>
            <div className="col-exchange">Exchange</div>
          </div>
          <div className="table-body">
            {orders.map((order, idx) => (
              <div key={order.order_id || idx} className="table-row">
                <div className="col-time">{formatTimestamp(order.timestamp)}</div>
                <div className="col-symbol">{order.symbol}</div>
                <div className={`col-side ${order.side?.toLowerCase()}`}>
                  {order.side}
                </div>
                <div className="col-type">{order.order_type}</div>
                <div className="col-quantity">{order.quantity}</div>
                <div className="col-price">
                  {order.filled_price 
                    ? `$${parseFloat(order.filled_price).toFixed(2)}`
                    : order.price 
                      ? `$${parseFloat(order.price).toFixed(2)}`
                      : 'Market'
                  }
                </div>
                <div className="col-status">
                  <span 
                    className="status-badge"
                    style={{ backgroundColor: getStatusColor(order.status) }}
                  >
                    {order.status}
                  </span>
                </div>
                <div className="col-exchange">{order.exchange?.toUpperCase()}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default OrderHistory;

