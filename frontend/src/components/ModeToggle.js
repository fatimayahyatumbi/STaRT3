import React from 'react';
import './ModeToggle.css';

function ModeToggle({ mode, setMode }) {
  return (
    <div className="mode-toggle">
      <button
        className={mode === 'simple' ? 'active' : ''}
        onClick={() => setMode('simple')}
      >
        Simple Mode
      </button>
      <button
        className={mode === 'advanced' ? 'active' : ''}
        onClick={() => setMode('advanced')}
      >
        Advanced Mode
      </button>
    </div>
  );
}

export default ModeToggle;


