import React from 'react';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';
import './SimpleView.css';

function SimpleView({ analysis }) {
  const { recommendation, stock_info, current_price } = analysis;
  const rec = recommendation || {};
  const recType = rec.recommendation || 'HOLD';
  
  const getIcon = () => {
    if (recType.includes('BUY')) return <TrendingUp className="icon buy" />;
    if (recType.includes('SELL')) return <TrendingDown className="icon sell" />;
    return <Minus className="icon hold" />;
  };

  const getColor = () => {
    if (recType.includes('BUY')) return '#10b981';
    if (recType.includes('SELL')) return '#ef4444';
    return '#6b7280';
  };

  const mainReasons = rec.reasoning?.slice(0, 2) || ['No specific reasons available'];

  return (
    <div className="simple-view">
      <div className="simple-card">
        <div className="recommendation-header">
          {getIcon()}
          <div>
            <h2 className="recommendation-title" style={{ color: getColor() }}>
              {recType}
            </h2>
            <div className="confidence">
              Confidence: <strong>{rec.confidence || 0}%</strong>
            </div>
          </div>
        </div>

        <div className="price-info">
          <div className="current-price">
            ${current_price?.toFixed(2) || 'N/A'}
          </div>
          <div className="stock-name">
            {stock_info?.longName || analysis.symbol}
          </div>
        </div>

        <div className="reasons">
          <h3>Key Reasons:</h3>
          <ul>
            {mainReasons.map((reason, idx) => (
              <li key={idx}>{reason}</li>
            ))}
          </ul>
        </div>

        <div className="targets">
          {rec.target_price && (
            <div className="target-item">
              <span className="label">Target:</span>
              <span className="value">${rec.target_price.toFixed(2)}</span>
            </div>
          )}
          {rec.stop_loss && (
            <div className="target-item">
              <span className="label">Stop Loss:</span>
              <span className="value">${rec.stop_loss.toFixed(2)}</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default SimpleView;


