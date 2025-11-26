import React from 'react';
import './RiskMetrics.css';

function RiskMetrics({ recommendation, indicators }) {
  const riskLevel = recommendation?.risk_level || 'MEDIUM';
  const liquidity = indicators?.liquidity_gates || {};

  const getRiskColor = (level) => {
    if (level === 'LOW') return '#10b981';
    if (level === 'MEDIUM') return '#f59e0b';
    return '#ef4444';
  };

  return (
    <div className="risk-metrics">
      <h3>Risk Metrics</h3>
      
      <div className="risk-level">
        <div className="label">Risk Level:</div>
        <div className="value" style={{ color: getRiskColor(riskLevel) }}>
          {riskLevel}
        </div>
      </div>

      <div className="liquidity-status">
        <div className="label">Liquidity Gate:</div>
        <div className={`value ${liquidity.avg_value_traded_ok ? 'passed' : 'failed'}`}>
          {liquidity.avg_value_traded_ok ? 'Passed' : 'Failed'}
        </div>
        {liquidity.avg_value_traded_20_millions && (
          <div className="liquidity-detail">
            Avg Value Traded: ${liquidity.avg_value_traded_20_millions?.toFixed(2)}M
          </div>
        )}
      </div>

      {recommendation?.target_price && recommendation?.stop_loss && (
        <div className="risk-reward">
          <div className="label">Risk/Reward:</div>
          <div className="value">
            Target: ${recommendation.target_price.toFixed(2)}
          </div>
          <div className="value">
            Stop: ${recommendation.stop_loss.toFixed(2)}
          </div>
        </div>
      )}
    </div>
  );
}

export default RiskMetrics;

