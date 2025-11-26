import React, { useState } from 'react';
import './AnalysisPanel.css';
import { API_URL } from '../config';

function AnalysisPanel({ symbol, analysis, loading, onRefreshAnalysis }) {
  const [expandedSections, setExpandedSections] = useState({
    technicals: false,
    patterns: false,
    smartMoney: false,
    targets: false,
    reasoning: false
  });

  const toggleSection = (section) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  if (loading) {
    return (
      <div className="analysis-panel">
        <div className="panel-loading">Loading analysis...</div>
      </div>
    );
  }

  if (!analysis || !analysis.recommendation) {
    return (
      <div className="analysis-panel">
        <div className="panel-empty">No analysis available</div>
      </div>
    );
  }

  const rec = analysis.recommendation;
  const indicators = analysis.indicators || {};
  const patterns = analysis.patterns || {};
  const smartMoney = patterns.smart_money || [];

  const getRecommendationColor = (recType) => {
    if (recType?.includes('BUY')) return '#00ff88';
    if (recType?.includes('SELL')) return '#ff4444';
    return '#888888';
  };

  return (
    <div className="analysis-panel">
      <div className="panel-header">
        <h3>Analysis</h3>
      </div>
      
      {/* Recommendation Card */}
      <div className="recommendation-card" style={{ borderColor: getRecommendationColor(rec.recommendation) }}>
        <div className="rec-header">
          <div className="rec-type" style={{ color: getRecommendationColor(rec.recommendation) }}>
            {rec.recommendation}
          </div>
          <div className="rec-confidence">
            Confidence: <strong>{rec.confidence?.toFixed(1)}%</strong>
          </div>
        </div>
        <div className="rec-score">
          Composite Score: <span className={rec.composite_score >= 0 ? 'positive' : 'negative'}>
            {rec.composite_score >= 0 ? '+' : ''}{rec.composite_score?.toFixed(1)}
          </span>
        </div>
      </div>

      {/* Expandable Technical Indicators */}
      <div className="expandable-section">
        <button 
          className="section-header" 
          onClick={() => toggleSection('technicals')}
        >
          <span>📊 Technical Indicators</span>
          <span className="expand-icon">{expandedSections.technicals ? '▼' : '▶'}</span>
        </button>
        {expandedSections.technicals && (
          <div className="section-content">
            <div className="indicators-grid">
              {/* RSI */}
              {indicators.rsi && (
                <div className="indicator-card">
                  <div className="indicator-name">RSI (14)</div>
                  <div className={`indicator-value ${indicators.rsi.value > 70 ? 'overbought' : indicators.rsi.value < 30 ? 'oversold' : 'neutral'}`}>
                    {indicators.rsi.value?.toFixed(1)}
                  </div>
                  <div className="indicator-status">
                    {indicators.rsi.value > 70 ? 'Overbought' : indicators.rsi.value < 30 ? 'Oversold' : 'Neutral'}
                  </div>
                </div>
              )}

              {/* MACD */}
              {indicators.macd && (
                <div className="indicator-card">
                  <div className="indicator-name">MACD</div>
                  <div className={`indicator-value ${indicators.macd.histogram >= 0 ? 'positive' : 'negative'}`}>
                    {indicators.macd.histogram?.toFixed(2)}
                  </div>
                  <div className="indicator-details">
                    <div>Signal: {indicators.macd.signal?.toFixed(2)}</div>
                    <div>Line: {indicators.macd.line?.toFixed(2)}</div>
                  </div>
                </div>
              )}

              {/* Moving Averages */}
              {indicators.moving_averages && (
                <>
                  <div className="indicator-card">
                    <div className="indicator-name">SMA (20)</div>
                    <div className="indicator-value">${indicators.moving_averages.sma_20?.toFixed(2)}</div>
                    <div className="indicator-status">
                      {analysis.current_price > indicators.moving_averages.sma_20 ? 'Above' : 'Below'}
                    </div>
                  </div>
                  <div className="indicator-card">
                    <div className="indicator-name">SMA (50)</div>
                    <div className="indicator-value">${indicators.moving_averages.sma_50?.toFixed(2)}</div>
                    <div className="indicator-status">
                      {analysis.current_price > indicators.moving_averages.sma_50 ? 'Above' : 'Below'}
                    </div>
                  </div>
                </>
              )}

              {/* Bollinger Bands */}
              {indicators.bollinger && (
                <div className="indicator-card">
                  <div className="indicator-name">Bollinger Bands</div>
                  <div className="indicator-details">
                    <div>Upper: ${indicators.bollinger.upper?.toFixed(2)}</div>
                    <div>Lower: ${indicators.bollinger.lower?.toFixed(2)}</div>
                    <div>Position: {indicators.bollinger.position?.toFixed(1)}%</div>
                  </div>
                </div>
              )}

              {/* Stochastic */}
              {indicators.stochastic && (
                <div className="indicator-card">
                  <div className="indicator-name">Stochastic</div>
                  <div className={`indicator-value ${indicators.stochastic.k > 80 ? 'overbought' : indicators.stochastic.k < 20 ? 'oversold' : 'neutral'}`}>
                    K: {indicators.stochastic.k?.toFixed(1)}%
                  </div>
                  <div className="indicator-details">
                    D: {indicators.stochastic.d?.toFixed(1)}%
                  </div>
                </div>
              )}

              {/* ATR */}
              {indicators.atr && (
                <div className="indicator-card">
                  <div className="indicator-name">ATR</div>
                  <div className="indicator-value">${indicators.atr.value?.toFixed(2)}</div>
                  <div className="indicator-details">
                    {indicators.atr.percent?.toFixed(2)}% volatility
                  </div>
                </div>
              )}

              {/* Volume */}
              {indicators.volume && (
                <div className="indicator-card">
                  <div className="indicator-name">Volume</div>
                  <div className={`indicator-value ${indicators.volume.ratio > 1.5 ? 'positive' : 'negative'}`}>
                    {indicators.volume.ratio?.toFixed(2)}x avg
                  </div>
                  <div className="indicator-status">
                    {indicators.volume.ratio > 1.5 ? 'High' : indicators.volume.ratio < 0.5 ? 'Low' : 'Normal'}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Expandable Patterns */}
      <div className="expandable-section">
        <button 
          className="section-header" 
          onClick={() => toggleSection('patterns')}
        >
          <span>🔍 Patterns Detected</span>
          <span className="expand-icon">{expandedSections.patterns ? '▼' : '▶'}</span>
        </button>
        {expandedSections.patterns && (
          <div className="section-content">
            {/* Hammers Details */}
            {patterns.hammers && patterns.hammers.length > 0 && (
              <div className="pattern-group">
                <div className="pattern-group-header">
                  <span>🔨 Hammers ({patterns.hammers.length})</span>
                  <span className="pattern-group-desc">Bullish reversal signals</span>
                </div>
                <div className="pattern-details-list">
                  {patterns.hammers.slice(0, 5).map((hammer, idx) => (
                    <div key={idx} className="pattern-detail-card">
                      <div className="pattern-detail-row">
                        <span>Date:</span>
                        <span>{new Date(hammer.date).toLocaleDateString()}</span>
                      </div>
                      <div className="pattern-detail-row">
                        <span>Price:</span>
                        <span className="positive">${hammer.price?.toFixed(2)}</span>
                      </div>
                      <div className="pattern-detail-row">
                        <span>Strength:</span>
                        <span className={hammer.strength >= 70 ? 'high' : hammer.strength >= 50 ? 'medium' : 'low'}>
                          {hammer.strength?.toFixed(0) || 'N/A'}%
                        </span>
                      </div>
                      <div className="pattern-detail-row">
                        <span>Validated:</span>
                        <span className={hammer.validated ? 'positive' : 'negative'}>
                          {hammer.validated ? 'Yes' : 'No'}
                        </span>
                      </div>
                      {hammer.trend && (
                        <div className="pattern-detail-row">
                          <span>Trend:</span>
                          <span className={hammer.trend === 'bullish' ? 'positive' : 'neutral'}>
                            {hammer.trend}
                          </span>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Elliott Waves Details */}
            {patterns.elliott_impulses && patterns.elliott_impulses.length > 0 && (
              <div className="pattern-group">
                <div className="pattern-group-header">
                  <span>🌊 Elliott Waves ({patterns.elliott_impulses.length})</span>
                  <span className="pattern-group-desc">Wave patterns detected</span>
                </div>
                <div className="pattern-details-list">
                  {patterns.elliott_impulses.slice(0, 3).map((impulse, idx) => (
                    <div key={idx} className="pattern-detail-card">
                      <div className="pattern-detail-row">
                        <span>Start Date:</span>
                        <span>{new Date(impulse.start_date).toLocaleDateString()}</span>
                      </div>
                      <div className="pattern-detail-row">
                        <span>Quality Score:</span>
                        <span className={impulse.quality_score >= 0.7 ? 'high' : impulse.quality_score >= 0.5 ? 'medium' : 'low'}>
                          {(impulse.quality_score * 100)?.toFixed(0) || 'N/A'}%
                        </span>
                      </div>
                      <div className="pattern-detail-row">
                        <span>Strength:</span>
                        <span className={impulse.strength >= 70 ? 'high' : impulse.strength >= 50 ? 'medium' : 'low'}>
                          {impulse.strength?.toFixed(0) || 'N/A'}%
                        </span>
                      </div>
                      <div className="pattern-detail-row">
                        <span>Total Move:</span>
                        <span className="positive">
                          {impulse.total_move >= 0 ? '+' : ''}{impulse.total_move?.toFixed(2) || 'N/A'}%
                        </span>
                      </div>
                      {impulse.wave3_volume_expansion !== undefined && (
                        <div className="pattern-detail-row">
                          <span>Wave 3 Volume:</span>
                          <span className={impulse.wave3_volume_expansion ? 'positive' : 'negative'}>
                            {impulse.wave3_volume_expansion ? 'Expanded' : 'Normal'}
                          </span>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* ABC Corrections */}
            {patterns.abc_corrections && patterns.abc_corrections.length > 0 && (
              <div className="pattern-group">
                <div className="pattern-group-header">
                  <span>📉 ABC Corrections ({patterns.abc_corrections.length})</span>
                  <span className="pattern-group-desc">Correction patterns</span>
                </div>
                <div className="pattern-details-list">
                  {patterns.abc_corrections.slice(0, 3).map((correction, idx) => (
                    <div key={idx} className="pattern-detail-card">
                      <div className="pattern-detail-row">
                        <span>Type:</span>
                        <span>{correction.type || 'Standard'}</span>
                      </div>
                      <div className="pattern-detail-row">
                        <span>Active:</span>
                        <span className={correction.is_active ? 'positive' : 'negative'}>
                          {correction.is_active ? 'Yes' : 'No'}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {(!patterns.hammers || patterns.hammers.length === 0) &&
             (!patterns.elliott_impulses || patterns.elliott_impulses.length === 0) &&
             (!patterns.abc_corrections || patterns.abc_corrections.length === 0) && (
              <div className="no-patterns">
                No patterns detected. Enable deep pattern detection for full analysis.
              </div>
            )}
          </div>
        )}
      </div>

      {/* Smart Money Zones - Expandable */}
      <div className="expandable-section">
        <button 
          className="section-header smart-money-header" 
          onClick={() => toggleSection('smartMoney')}
        >
          <span>💰 Smart Money Zones {smartMoney.length > 0 && `(${smartMoney.length})`}</span>
          <span className="expand-icon">{expandedSections.smartMoney ? '▼' : '▶'}</span>
        </button>
        {expandedSections.smartMoney && (
          <div className="section-content">
            {smartMoney.length > 0 ? (
              <div className="smart-money-list">
                {smartMoney.map((sm, idx) => (
                  <div key={idx} className="smart-money-card">
                    <div className="sm-header">
                      <span className="sm-label">Zone {idx + 1}</span>
                      {sm.is_still_opportunity && (
                        <span className="sm-active">ACTIVE</span>
                      )}
                    </div>
                    <div className="sm-details">
                      <div className="sm-row">
                        <span>Entry Price:</span>
                        <span className="sm-price">${sm.entry_price?.toFixed(2)}</span>
                      </div>
                      {sm.wave1_start_price && sm.wave1_end_price && sm.wave2_end_price && (
                        <div className="sm-row">
                          <span>Wave 2 Retrace:</span>
                          <span>
                            {sm.retracement_percent ? (sm.retracement_percent * 100).toFixed(1) : 
                             (Math.abs((sm.wave2_end_price - sm.wave1_end_price) / (sm.wave1_end_price - sm.wave1_start_price)) * 100).toFixed(1)}%
                          </span>
                        </div>
                      )}
                      {sm.target_price && (
                        <div className="sm-row">
                          <span>Target:</span>
                          <span className="sm-target">${sm.target_price?.toFixed(2)}</span>
                        </div>
                      )}
                      {sm.stop_loss && (
                        <div className="sm-row">
                          <span>Stop Loss:</span>
                          <span className="sm-stop">${sm.stop_loss?.toFixed(2)}</span>
                        </div>
                      )}
                      <div className="sm-row">
                        <span>Confidence:</span>
                        <span className={`sm-strength ${sm.confidence >= 70 ? 'high' : sm.confidence >= 50 ? 'medium' : 'low'}`}>
                          {sm.confidence?.toFixed(0) || sm.score?.toFixed(0) || 'N/A'}%
                        </span>
                      </div>
                      {sm.rationale && (
                        <div className="sm-row">
                          <span>Rationale:</span>
                          <span style={{ fontSize: '10px', color: '#888888' }}>{sm.rationale}</span>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="no-smart-money">
                <div>No Smart Money zones detected.</div>
                <button 
                  className="enable-deep-btn"
                  onClick={async () => {
                    if (onRefreshAnalysis) {
                      await onRefreshAnalysis(symbol, true);
                    }
                  }}
                >
                  🔍 Enable Deep Pattern Detection
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Component Scores */}
      <div className="expandable-section">
        <button 
          className="section-header" 
          onClick={() => toggleSection('targets')}
        >
          <span>🎯 Targets & Stops</span>
          <span className="expand-icon">{expandedSections.targets ? '▼' : '▶'}</span>
        </button>
        {expandedSections.targets && (
          <div className="section-content">
            <div className="scores-grid">
              <div className="score-item">
                <span className="score-label">Technical</span>
                <span className={`score-value ${rec.component_scores?.technical >= 0 ? 'positive' : 'negative'}`}>
                  {rec.component_scores?.technical >= 0 ? '+' : ''}{rec.component_scores?.technical?.toFixed(1)}
                </span>
              </div>
              <div className="score-item">
                <span className="score-label">Patterns</span>
                <span className={`score-value ${rec.component_scores?.patterns >= 0 ? 'positive' : 'negative'}`}>
                  {rec.component_scores?.patterns >= 0 ? '+' : ''}{rec.component_scores?.patterns?.toFixed(1)}
                </span>
              </div>
              <div className="score-item">
                <span className="score-label">Price Action</span>
                <span className={`score-value ${rec.component_scores?.price_action >= 0 ? 'positive' : 'negative'}`}>
                  {rec.component_scores?.price_action >= 0 ? '+' : ''}{rec.component_scores?.price_action?.toFixed(1)}
                </span>
              </div>
            </div>
            {rec.target_price && rec.stop_loss && (
              <div className="targets-list">
                <div className="target-item">
                  <span>Target Price:</span>
                  <span className="positive">${rec.target_price.toFixed(2)}</span>
                </div>
                <div className="target-item">
                  <span>Stop Loss:</span>
                  <span className="negative">${rec.stop_loss.toFixed(2)}</span>
                </div>
                {rec.take_profit && (
                  <div className="target-item">
                    <span>Take Profit:</span>
                    <span className="positive">${rec.take_profit.toFixed(2)}</span>
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Reasoning */}
      {rec.reasoning && rec.reasoning.length > 0 && (
        <div className="expandable-section">
          <button 
            className="section-header" 
            onClick={() => toggleSection('reasoning')}
          >
            <span>💡 Reasoning</span>
            <span className="expand-icon">{expandedSections.reasoning ? '▼' : '▶'}</span>
          </button>
          {expandedSections.reasoning && (
            <div className="section-content">
              <ul className="reasoning-list">
                {rec.reasoning.map((reason, idx) => (
                  <li key={idx}>{reason}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default AnalysisPanel;
