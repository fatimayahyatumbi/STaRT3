import React from 'react';
import './PatternDetails.css';

function PatternDetails({ patterns }) {
  const hammers = patterns?.hammers || [];
  const elliott = patterns?.elliott_impulses || [];
  const abc = patterns?.abc_corrections || [];

  return (
    <div className="pattern-details">
      <h3>Pattern Details</h3>
      
      {hammers.length > 0 && (
        <div className="pattern-group">
          <h4>Hammers ({hammers.length})</h4>
          {hammers.slice(0, 3).map((hammer, idx) => (
            <div key={idx} className="pattern-item">
              <div>Price: ${hammer.price?.toFixed(2)}</div>
              <div>Strength: {hammer.strength}%</div>
              <div>Validated: {hammer.validated ? 'Yes' : 'No'}</div>
            </div>
          ))}
        </div>
      )}

      {elliott.length > 0 && (
        <div className="pattern-group">
          <h4>Elliott Wave Impulses ({elliott.length})</h4>
          {elliott.slice(0, 2).map((impulse, idx) => (
            <div key={idx} className="pattern-item">
              <div>Quality: {impulse.quality_score}</div>
              <div>Strength: {impulse.strength}%</div>
              <div>Total Move: {impulse.total_move?.toFixed(2)}%</div>
            </div>
          ))}
        </div>
      )}

      {abc.length > 0 && (
        <div className="pattern-group">
          <h4>ABC Corrections ({abc.length})</h4>
          {abc.slice(0, 2).map((correction, idx) => (
            <div key={idx} className="pattern-item">
              <div>Type: {correction.type}</div>
              <div>Active: {correction.is_active ? 'Yes' : 'No'}</div>
            </div>
          ))}
        </div>
      )}

      {hammers.length === 0 && elliott.length === 0 && abc.length === 0 && (
        <div className="no-patterns">No patterns detected</div>
      )}
    </div>
  );
}

export default PatternDetails;

