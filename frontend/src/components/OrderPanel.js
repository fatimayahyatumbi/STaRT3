import React, { useState } from 'react';
import './OrderPanel.css';
import { API_URL } from '../config';

function OrderPanel({ symbol, analysis }) {
  const [orderType, setOrderType] = useState('MARKET');
  const [quantity, setQuantity] = useState('');
  const [price, setPrice] = useState('');
  const [exchange, setExchange] = useState('alpaca');
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState(null);

  const currentPrice = analysis?.current_price || 0;
  const recommendation = analysis?.recommendation?.recommendation || 'HOLD';

  const handleSubmit = async (side) => {
    if (!quantity || parseFloat(quantity) <= 0) {
      setMessage({ type: 'error', text: 'Please enter a valid quantity' });
      return;
    }

    if (orderType === 'LIMIT' && (!price || parseFloat(price) <= 0)) {
      setMessage({ type: 'error', text: 'Please enter a valid limit price' });
      return;
    }

    setLoading(true);
    setMessage(null);

    try {
      const orderData = {
        symbol: symbol,
        side: side.toLowerCase(),
        order_type: orderType.toLowerCase(),
        quantity: parseFloat(quantity),
        exchange: exchange
      };

      if (orderType === 'LIMIT') {
        orderData.price = parseFloat(price);
      }

      const response = await fetch(`${API_URL}/api/trade/execute`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(orderData)
      });

      const result = await response.json();

      if (result.ok) {
        setMessage({ 
          type: 'success', 
          text: `Order ${side} ${quantity} ${symbol} submitted successfully!` 
        });
        // Reset form
        setQuantity('');
        setPrice('');
      } else {
        setMessage({ 
          type: 'error', 
          text: result.error || 'Order execution failed' 
        });
      }
    } catch (error) {
      setMessage({ 
        type: 'error', 
        text: `Error: ${error.message}` 
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="order-panel">
      <div className="panel-header">
        <h3>Order Entry</h3>
      </div>
      
      <div className="order-form">
        <div className="form-group">
          <label>Symbol</label>
          <input type="text" value={symbol} readOnly className="symbol-input" />
        </div>

        <div className="form-group">
          <label>Exchange</label>
          <select value={exchange} onChange={(e) => setExchange(e.target.value)}>
            <option value="alpaca">Alpaca (NYSE)</option>
            <option value="binance">Binance (Crypto)</option>
          </select>
        </div>

        <div className="form-group">
          <label>Order Type</label>
          <select value={orderType} onChange={(e) => setOrderType(e.target.value)}>
            <option value="MARKET">Market</option>
            <option value="LIMIT">Limit</option>
          </select>
        </div>

        {orderType === 'LIMIT' && (
          <div className="form-group">
            <label>Limit Price</label>
            <input
              type="number"
              value={price}
              onChange={(e) => setPrice(e.target.value)}
              placeholder={currentPrice.toFixed(2)}
              step="0.01"
            />
          </div>
        )}

        <div className="form-group">
          <label>Quantity</label>
          <input
            type="number"
            value={quantity}
            onChange={(e) => setQuantity(e.target.value)}
            placeholder="0"
            min="1"
            step="1"
          />
        </div>

        {message && (
          <div className={`order-message ${message.type}`}>
            {message.text}
          </div>
        )}

        <div className="order-buttons">
          <button
            className="buy-button"
            onClick={() => handleSubmit('BUY')}
            disabled={loading || !quantity || recommendation.includes('SELL')}
          >
            {loading ? 'Processing...' : 'BUY'}
          </button>
          <button
            className="sell-button"
            onClick={() => handleSubmit('SELL')}
            disabled={loading || !quantity || recommendation.includes('BUY')}
          >
            {loading ? 'Processing...' : 'SELL'}
          </button>
        </div>

        {currentPrice > 0 && (
          <div className="order-info">
            <div className="info-item">
              <span>Current Price:</span>
              <span>${currentPrice.toFixed(2)}</span>
            </div>
            {quantity && (
              <div className="info-item">
                <span>Estimated Value:</span>
                <span>${(parseFloat(quantity) * currentPrice).toFixed(2)}</span>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default OrderPanel;
