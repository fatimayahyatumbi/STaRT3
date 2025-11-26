import React, { useState, useEffect } from 'react';
import axios from 'axios';
import SimpleView from './SimpleView';
import AdvancedView from './AdvancedView';
import './StockDashboard.css';

function StockDashboard({ mode }) {
  const [symbol, setSymbol] = useState('AAPL');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [analysis, setAnalysis] = useState(null);

  const fetchAnalysis = async (sym, deep = false) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await axios.get(`/api/stock/${sym}`, {
        params: {
          period: '1y',
          deep: deep || mode === 'advanced'
        }
      });
      
      if (response.data.ok) {
        setAnalysis(response.data);
      } else {
        setError(response.data.message || 'Analysis failed');
      }
    } catch (err) {
      setError(err.response?.data?.message || err.message || 'Failed to fetch analysis');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (symbol) {
      fetchAnalysis(symbol);
    }
  }, [symbol, mode]);

  const handleSearch = (e) => {
    e.preventDefault();
    const inputSymbol = e.target.symbol.value.toUpperCase();
    if (inputSymbol) {
      setSymbol(inputSymbol);
    }
  };

  return (
    <div className="stock-dashboard">
      <div className="search-bar">
        <form onSubmit={handleSearch}>
          <input
            type="text"
            name="symbol"
            placeholder="Enter symbol (e.g., AAPL)"
            defaultValue={symbol}
          />
          <button type="submit">Analyze</button>
        </form>
      </div>

      {loading && <div className="loading">Loading analysis...</div>}
      {error && <div className="error">Error: {error}</div>}

      {analysis && !loading && (
        <>
          {mode === 'simple' ? (
            <SimpleView analysis={analysis} />
          ) : (
            <AdvancedView analysis={analysis} />
          )}
        </>
      )}
    </div>
  );
}

export default StockDashboard;


