import React from 'react';
import './ComponentScores.css';

function ComponentScores({ recommendation }) {
  const scores = recommendation?.component_scores || {};
  const composite = recommendation?.composite_score || 0;

  return (
    <div className="component-scores">
      <h3>Component Scores</h3>
      <div className="composite-score">
        <div className="score-label">Composite Score</div>
        <div className={`score-value ${composite >= 0 ? 'positive' : 'negative'}`}>
          {composite > 0 ? '+' : ''}{composite.toFixed(1)}
        </div>
      </div>
      
      <div className="score-breakdown">
        <div className="score-item">
          <span className="label">Technical:</span>
          <span className={`value ${scores.technical >= 0 ? 'positive' : 'negative'}`}>
            {scores.technical >= 0 ? '+' : ''}{scores.technical?.toFixed(1) || 0}
          </span>
        </div>
        <div className="score-item">
          <span className="label">Patterns:</span>
          <span className={`value ${scores.patterns >= 0 ? 'positive' : 'negative'}`}>
            {scores.patterns >= 0 ? '+' : ''}{scores.patterns?.toFixed(1) || 0}
          </span>
        </div>
        <div className="score-item">
          <span className="label">News:</span>
          <span className={`value ${scores.news_sentiment >= 0 ? 'positive' : 'negative'}`}>
            {scores.news_sentiment >= 0 ? '+' : ''}{scores.news_sentiment?.toFixed(1) || 0}
          </span>
        </div>
        <div className="score-item">
          <span className="label">Price Action:</span>
          <span className={`value ${scores.price_action >= 0 ? 'positive' : 'negative'}`}>
            {scores.price_action >= 0 ? '+' : ''}{scores.price_action?.toFixed(1) || 0}
          </span>
        </div>
      </div>

      {recommendation?.top_contributors && (
        <div className="top-contributors">
          <h4>Top Contributors</h4>
          <ul>
            {recommendation.top_contributors.map((contrib, idx) => (
              <li key={idx}>
                <strong>{contrib.factor}:</strong> {contrib.explanation}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export default ComponentScores;

