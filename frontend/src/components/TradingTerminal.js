import React, { useState, useEffect } from 'react';
import Watchlist from './Watchlist';
import MainChart from './MainChart';
import AnalysisPanel from './AnalysisPanel';
import SmartMoneyScanner from './SmartMoneyScanner';
import StatusBar from './StatusBar';
import MenuBar from './MenuBar';
import { API_URL } from '../config';
import './TradingTerminal.css';

function TradingTerminal() {
  const [selectedSymbol, setSelectedSymbol] = useState('AAPL');
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('analysis'); // 'analysis' or 'scanner'


  useEffect(() => {
    if (selectedSymbol) {
      fetchAnalysis(selectedSymbol);
    }
  }, [selectedSymbol]);

  const fetchAnalysis = async (symbol) => {
    setLoading(true);
    try {
      // Request deep pattern detection to get Smart Money zones
      const response = await fetch(`${API_URL}/api/stock/${symbol}?period=1y&deep=true`);
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const data = await response.json();
      if (data.ok) {
        setAnalysis(data);
      }
    } catch (error) {
      console.error('Error fetching analysis:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="trading-terminal">
      <MenuBar />
      <div className="terminal-layout">
        <div className="left-panel">
          <Watchlist
            selectedSymbol={selectedSymbol}
            onSelectSymbol={setSelectedSymbol}
          />
        </div>
        <div className="center-panel">
          <MainChart
            symbol={selectedSymbol}
            analysis={analysis}
            loading={loading}
          />
        </div>
        <div className="right-panel">
          <div className="panel-tabs">
            <button 
              className={`tab-button ${activeTab === 'analysis' ? 'active' : ''}`}
              onClick={() => setActiveTab('analysis')}
            >
              Analysis
            </button>
            <button 
              className={`tab-button ${activeTab === 'scanner' ? 'active' : ''}`}
              onClick={() => setActiveTab('scanner')}
            >
              Smart Money Scanner
            </button>
          </div>
          {activeTab === 'analysis' ? (
            <AnalysisPanel
              symbol={selectedSymbol}
              analysis={analysis}
              loading={loading}
              onRefreshAnalysis={async (symbol, deep) => {
                setLoading(true);
                try {
                  const response = await fetch(`${API_URL}/api/stock/${symbol}?period=1y&deep=${deep}&force_refresh=true`);
                  if (response.ok) {
                    const data = await response.json();
                    if (data.ok) {
                      setAnalysis(data);
                    }
                  }
                } catch (error) {
                  console.error('Error refreshing analysis:', error);
                } finally {
                  setLoading(false);
                }
              }}
            />
          ) : (
            <SmartMoneyScanner
              onSelectSymbol={(symbol) => {
                setSelectedSymbol(symbol);
                setActiveTab('analysis');
              }}
            />
          )}
        </div>
      </div>
      <StatusBar analysis={analysis} />
    </div>
  );
}

export default TradingTerminal;

