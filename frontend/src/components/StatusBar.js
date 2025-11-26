import React from 'react';
import './StatusBar.css';

function StatusBar({ analysis }) {
  const getStatusColor = () => {
    if (!analysis) return '#888888';
    const rec = analysis.recommendation?.recommendation || 'HOLD';
    if (rec.includes('BUY')) return '#00ff88';
    if (rec.includes('SELL')) return '#ff4444';
    return '#888888';
  };

  return (
    <div className="status-bar">
      <div className="status-left">
        <span className="status-indicator" style={{ backgroundColor: getStatusColor() }}></span>
        <span className="status-text">
          {analysis?.recommendation?.recommendation || 'HOLD'} | 
          Confidence: {analysis?.recommendation?.confidence?.toFixed(1) || 0}%
        </span>
      </div>
      <div className="status-right">
        <span>NYSE Terminal v3.0</span>
        <span>|</span>
        <span>{new Date().toLocaleTimeString()}</span>
      </div>
    </div>
  );
}

export default StatusBar;


