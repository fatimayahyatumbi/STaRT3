import React, { useRef } from 'react';
import Plot from 'react-plotly.js';
import './PriceChart.css';

function PriceChart({ analysis }) {
  const chartRef = useRef(null);

  if (!analysis || !analysis.indicators) {
    return (
      <div className="chart-placeholder">
        <p>No chart data available</p>
      </div>
    );
  }

  // Generate sample candlestick data
  // In production, this would come from the API
  const dates = Array.from({ length: 100 }, (_, i) => {
    const date = new Date();
    date.setDate(date.getDate() - (100 - i));
    return date.toISOString().split('T')[0];
  });

  const basePrice = analysis.current_price || 100;
  const prices = Array.from({ length: 100 }, (_, i) => {
    const trend = (i / 100) * 5; // Slight upward trend
    const noise = (Math.random() - 0.5) * 3;
    return basePrice + trend + noise;
  });

  const layout = {
    paper_bgcolor: '#0a0e27',
    plot_bgcolor: '#0a0e27',
    font: { color: '#ffffff', family: 'monospace', size: 11 },
    xaxis: {
      gridcolor: '#1a1f3a',
      showgrid: true,
      type: 'date',
      color: '#888888'
    },
    yaxis: {
      gridcolor: '#1a1f3a',
      showgrid: true,
      side: 'right',
      color: '#888888'
    },
    margin: { l: 0, r: 50, t: 0, b: 30 },
    showlegend: false,
    height: 500
  };

  const candlestickData = {
    x: dates,
    open: prices.map((p, i) => i > 0 ? prices[i - 1] : p - 1),
    high: prices.map(p => p + Math.random() * 2 + 1),
    low: prices.map(p => p - Math.random() * 2 - 1),
    close: prices,
    type: 'candlestick',
    increasing: { line: { color: '#00ff88', width: 1 }, fillcolor: '#00ff88' },
    decreasing: { line: { color: '#ff4444', width: 1 }, fillcolor: '#ff4444' }
  };

  return (
    <div className="price-chart-container" ref={chartRef}>
      <Plot
        data={[candlestickData]}
        layout={layout}
        config={{ 
          displayModeBar: false, 
          responsive: true,
          staticPlot: false
        }}
        style={{ width: '100%', height: '100%' }}
      />
    </div>
  );
}

export default PriceChart;
