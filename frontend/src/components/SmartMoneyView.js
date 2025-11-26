import React from 'react';
import './SmartMoneyView.css';

function SmartMoneyView({ patterns }) {
  const smartMoney = patterns?.smart_money || [];

  if (smartMoney.length === 0) {
    return (
      <div className="smart-money-view">
        <h3>Smart Money Signals</h3>
        <div className="no-signals">No Smart Money entry points detected</div>
      </div>
    );
  }

  return (
    <div className="smart-money-view">
      <h3>Smart Money Signals</h3>
      {smartMoney.map((sm, idx) => (
        <div key={idx} className="smart-money-signal">
          <div className="signal-header">
            <span className={`status ${sm.is_still_opportunity ? 'active' : 'past'}`}>
              {sm.is_still_opportunity ? 'Active Opportunity' : 'Past Entry'}
            </span>
            <span className="confidence">{sm.confidence}% confidence</span>
          </div>
          <div className="signal-details">
            <div className="price-info">
              <div>Entry: ${sm.entry_price?.toFixed(2)}</div>
              <div>Current: ${sm.current_price?.toFixed(2)}</div>
              <div className={`difference ${sm.price_difference >= 0 ? 'positive' : 'negative'}`}>
                {sm.price_difference >= 0 ? '+' : ''}{sm.price_difference?.toFixed(2)}%
              </div>
            </div>
            <div className="rationale">{sm.rationale}</div>
          </div>
        </div>
      ))}
    </div>
  );
}

export default SmartMoneyView;

