import React, { useState } from 'react';
import './SmartMoneyScanner.css';
import { API_URL } from '../config';

function SmartMoneyScanner({ onSelectSymbol }) {
  const [scanning, setScanning] = useState(false);
  const [candidates, setCandidates] = useState([]);
  const [error, setError] = useState(null);

  const handleScan = async () => {
    setScanning(true);
    setError(null);
    setCandidates([]);

    try {
      const response = await fetch(`${API_URL}/api/smart-money/scan`);
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const data = await response.json();
      if (data.ok) {
        setCandidates(data.candidates || []);
      } else {
        setError(data.error || 'Scan failed');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setScanning(false);
    }
  };

  return (
    <div className="smart-money-scanner">
      <div className="scanner-header">
        <h3>💰 Smart Money Scanner</h3>
        <button 
          className="scan-button"
          onClick={handleScan}
          disabled={scanning}
        >
          {scanning ? 'Scanning...' : 'Scan All Stocks'}
        </button>
      </div>

      {error && (
        <div className="scanner-error">{error}</div>
      )}

      {scanning && (
        <div className="scanner-loading">
          Scanning stocks for Smart Money opportunities...
        </div>
      )}

      {candidates.length > 0 && (
        <div className="candidates-list">
          <div className="candidates-header">
            <span>Top {candidates.length} Smart Money Candidates</span>
          </div>
          {candidates.map((candidate, idx) => (
            <div 
              key={idx} 
              className="candidate-card"
              onClick={() => onSelectSymbol && onSelectSymbol(candidate.symbol)}
            >
              <div className="candidate-rank">#{idx + 1}</div>
              <div className="candidate-info">
                <div className="candidate-symbol">{candidate.symbol}</div>
                <div className="candidate-details">
                  <div className="candidate-detail-row">
                    <span>Entry:</span>
                    <span className="candidate-price">${candidate.entry_price?.toFixed(2)}</span>
                  </div>
                  <div className="candidate-detail-row">
                    <span>Current:</span>
                    <span>${candidate.current_price?.toFixed(2)}</span>
                  </div>
                  <div className="candidate-detail-row">
                    <span>Confidence:</span>
                    <span className={`candidate-confidence ${candidate.confidence >= 70 ? 'high' : candidate.confidence >= 50 ? 'medium' : 'low'}`}>
                      {candidate.confidence?.toFixed(0)}%
                    </span>
                  </div>
                  {candidate.target_price && (
                    <div className="candidate-detail-row">
                      <span>Target:</span>
                      <span className="candidate-target">${candidate.target_price?.toFixed(2)}</span>
                    </div>
                  )}
                  {candidate.score && (
                    <div className="candidate-detail-row">
                      <span>Score:</span>
                      <span className="candidate-score">{candidate.score}</span>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {!scanning && candidates.length === 0 && !error && (
        <div className="scanner-empty">
          Click "Scan All Stocks" to find the top Smart Money opportunities
        </div>
      )}
    </div>
  );
}

export default SmartMoneyScanner;


