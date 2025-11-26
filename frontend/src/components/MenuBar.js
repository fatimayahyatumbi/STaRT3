import React from 'react';
import './MenuBar.css';

function MenuBar() {
  return (
    <div className="menu-bar">
      <div className="menu-left">
        <div className="logo">NYSE Analysis Terminal</div>
        <div className="menu-item">Analysis</div>
        <div className="menu-item">Indicators</div>
        <div className="menu-item">Patterns</div>
        <div className="menu-item">Help</div>
      </div>
      <div className="menu-right">
        <div className="menu-item">Settings</div>
      </div>
    </div>
  );
}

export default MenuBar;

