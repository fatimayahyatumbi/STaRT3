import React, { useState } from 'react';
import './Watchlist.css';
import { API_URL } from '../config';

function Watchlist({ selectedSymbol, onSelectSymbol }) {
  const [searchQuery, setSearchQuery] = useState(selectedSymbol || '');
  const [searchResults, setSearchResults] = useState([]);
  const [searching, setSearching] = useState(false);
  const [currentPrice, setCurrentPrice] = useState(null);

  // Fetch price for selected symbol
  React.useEffect(() => {
    if (selectedSymbol) {
      setSearchQuery(selectedSymbol);
      fetchPrice(selectedSymbol);
    }
  }, [selectedSymbol]);

  const fetchPrice = async (symbol) => {
    try {
      const response = await fetch(`${API_URL}/api/recommendation/${symbol}`);
      if (response.ok) {
        const data = await response.json();
        if (data.ok && data.current_price) {
          setCurrentPrice(data.current_price);
        }
      }
    } catch (error) {
      console.error(`Error fetching price for ${symbol}:`, error);
    }
  };

  const handleSearch = async (query) => {
    if (!query || query.length < 1) {
      setSearchResults([]);
      return;
    }

    setSearching(true);
    try {
      // Try to fetch data for the symbol to validate it exists
      const upperQuery = query.toUpperCase().trim();
      const response = await fetch(`${API_URL}/api/recommendation/${upperQuery}`);
      
      if (response.ok) {
        const data = await response.json();
        if (data.ok) {
          // Symbol exists and is valid
          setSearchResults([{
            symbol: upperQuery,
            price: data.current_price || data.recommendation?.current_price || 0
          }]);
          setCurrentPrice(data.current_price || data.recommendation?.current_price);
        } else {
          setSearchResults([]);
        }
      } else {
        setSearchResults([]);
      }
    } catch (error) {
      console.error('Error searching:', error);
      setSearchResults([]);
    } finally {
      setSearching(false);
    }
  };

  const handleSelectSymbol = (symbol) => {
    if (onSelectSymbol) {
      onSelectSymbol(symbol);
    }
    setSearchQuery(symbol);
    setSearchResults([]);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && searchQuery.trim()) {
      const upperQuery = searchQuery.toUpperCase().trim();
      handleSelectSymbol(upperQuery);
      handleSearch(upperQuery);
    }
  };

  return (
    <div className="watchlist">
      <div className="watchlist-header">
        <h3>Search Stock</h3>
      </div>

      <div className="search-container">
        <input
          type="text"
          className="symbol-search-input"
          placeholder="Enter symbol (e.g., AAPL, MSFT, TSLA)"
          value={searchQuery}
          onChange={(e) => {
            const query = e.target.value;
            setSearchQuery(query);
            if (query.length >= 1) {
              handleSearch(query);
            } else {
              setSearchResults([]);
            }
          }}
          onKeyPress={handleKeyPress}
          autoFocus
        />
        {searching && (
          <div className="search-loading">Searching...</div>
        )}
        {searchResults.length > 0 && (
          <div className="search-results">
            {searchResults.map((result) => (
              <div
                key={result.symbol}
                className={`search-result-item ${selectedSymbol === result.symbol ? 'active' : ''}`}
                onClick={() => handleSelectSymbol(result.symbol)}
              >
                <div className="result-symbol">{result.symbol}</div>
                {result.price > 0 && (
                  <div className="result-price">${result.price.toFixed(2)}</div>
                )}
              </div>
            ))}
          </div>
        )}
        {searchQuery && searchResults.length === 0 && !searching && searchQuery.length >= 1 && (
          <div className="search-no-results">Symbol not found. Try another ticker.</div>
        )}
      </div>

      {selectedSymbol && currentPrice && (
        <div className="current-symbol-info">
          <div className="current-symbol-header">
            <span className="current-symbol-name">{selectedSymbol}</span>
            <span className="current-symbol-price">${currentPrice.toFixed(2)}</span>
          </div>
        </div>
      )}
    </div>
  );
}

export default Watchlist;
