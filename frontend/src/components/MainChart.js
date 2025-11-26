import React from 'react';
import PriceChart from './PriceChart';
import './MainChart.css';

function MainChart({ symbol, analysis, loading }) {
  return (
    <div className="main-chart">
      <div className="chart-header">
        <div className="symbol-info">
          <h2>{symbol}</h2>
          {analysis?.stock_info && (
            <div className="stock-name">{analysis.stock_info.longName}</div>
          )}
        </div>
        <div className="price-info">
          {analysis?.current_price && (
            <>
              <div className="current-price">${analysis.current_price.toFixed(2)}</div>
              {analysis.indicators?.price_action && (
                <div className={`price-change ${analysis.indicators.price_action.change >= 0 ? 'positive' : 'negative'}`}>
                  {analysis.indicators.price_action.change >= 0 ? '+' : ''}
                  {analysis.indicators.price_action.change?.toFixed(2)} (
                  {analysis.indicators.price_action.change_percent >= 0 ? '+' : ''}
                  {analysis.indicators.price_action.change_percent?.toFixed(2)}%)
                </div>
              )}
            </>
          )}
        </div>
      </div>
      <div className="chart-container">
        {loading ? (
          <div className="chart-loading">Loading chart data...</div>
        ) : (
          <PriceChart analysis={analysis} />
        )}
      </div>
    </div>
  );
}

export default MainChart;


