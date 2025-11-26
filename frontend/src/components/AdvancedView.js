import React from 'react';
import PriceChart from './PriceChart';
import ComponentScores from './ComponentScores';
import PatternDetails from './PatternDetails';
import SmartMoneyView from './SmartMoneyView';
import RiskMetrics from './RiskMetrics';
import './AdvancedView.css';

function AdvancedView({ analysis }) {
  const { recommendation, indicators, patterns, stock_info, current_price } = analysis;

  return (
    <div className="advanced-view">
      <div className="advanced-header">
        <h2>{stock_info?.longName || analysis.symbol}</h2>
        <div className="current-price-large">
          ${current_price?.toFixed(2) || 'N/A'}
        </div>
        <div className={`recommendation-badge ${recommendation?.recommendation?.toLowerCase().replace('_', '-')}`}>
          {recommendation?.recommendation || 'HOLD'}
          <span className="confidence-badge">
            {recommendation?.confidence || 0}% confidence
          </span>
        </div>
      </div>

      <div className="advanced-grid">
        <div className="chart-section">
          <PriceChart analysis={analysis} />
        </div>

        <div className="scores-section">
          <ComponentScores recommendation={recommendation} />
        </div>

        <div className="patterns-section">
          <PatternDetails patterns={patterns} />
        </div>

        <div className="smart-money-section">
          <SmartMoneyView patterns={patterns} />
        </div>

        <div className="risk-section">
          <RiskMetrics recommendation={recommendation} indicators={indicators} />
        </div>
      </div>
    </div>
  );
}

export default AdvancedView;


