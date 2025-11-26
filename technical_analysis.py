"""
Technical Analysis Module - Calculates all technical indicators
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import logging
import config

logger = logging.getLogger(__name__)


class TechnicalAnalyzer:
    """Calculates technical indicators for stock analysis"""
    
    def __init__(self):
        self.rsi_period = config.RSI_PERIOD
        self.macd_fast = config.MACD_FAST
        self.macd_slow = config.MACD_SLOW
        self.macd_signal = config.MACD_SIGNAL
        self.sma_short = config.SMA_SHORT
        self.sma_long = config.SMA_LONG
        self.bb_period = config.BOLLINGER_PERIOD
        self.bb_std = config.BOLLINGER_STD
        self.atr_period = config.ATR_PERIOD
        self.stoch_period = config.STOCHASTIC_PERIOD
    
    def calculate_all_indicators(self, df: pd.DataFrame) -> Dict:
        """
        Calculates all technical indicators
        
        Args:
            df: DataFrame with OHLCV data
            
        Returns:
            Dict with all indicator values and series
        """
        if df is None or df.empty or len(df) < 50:
            logger.warning("Insufficient data for technical analysis")
            return {}
        
        df = df.copy()
        df = df.sort_values('date').reset_index(drop=True)
        
        # Ensure numeric columns
        for col in ['open', 'high', 'low', 'close', 'volume']:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        df = df.dropna(subset=['close'])
        
        if len(df) < 50:
            return {}
        
        indicators = {}
        
        try:
            # RSI
            indicators['rsi'] = self._calculate_rsi(df)
            
            # MACD
            indicators['macd'] = self._calculate_macd(df)
            
            # Moving Averages
            indicators['moving_averages'] = self._calculate_moving_averages(df)
            
            # Bollinger Bands
            indicators['bollinger_bands'] = self._calculate_bollinger_bands(df)
            
            # Stochastic
            indicators['stochastic'] = self._calculate_stochastic(df)
            
            # ATR
            indicators['atr'] = self._calculate_atr(df)
            
            # Volume Analysis
            indicators['volume'] = self._calculate_volume_analysis(df)
            
            # Support and Resistance
            indicators['support_resistance'] = self._calculate_support_resistance(df)
            
            # Price Action
            indicators['price_action'] = self._calculate_price_action(df)
            
            # Liquidity Gates
            indicators['liquidity_gates'] = self._calculate_liquidity_gates(df)
            
        except Exception as e:
            logger.error(f"Error calculating indicators: {str(e)}")
        
        return indicators
    
    def _calculate_rsi(self, df: pd.DataFrame) -> Dict:
        """Calculate RSI"""
        close = df['close']
        delta = close.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.rsi_period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return {
            'value': float(rsi.iloc[-1]) if not pd.isna(rsi.iloc[-1]) else 50.0,
            'series': rsi.fillna(50).tolist()
        }
    
    def _calculate_macd(self, df: pd.DataFrame) -> Dict:
        """Calculate MACD"""
        close = df['close']
        ema_fast = close.ewm(span=self.macd_fast, adjust=False).mean()
        ema_slow = close.ewm(span=self.macd_slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=self.macd_signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return {
            'macd': float(macd_line.iloc[-1]) if not pd.isna(macd_line.iloc[-1]) else 0.0,
            'signal': float(signal_line.iloc[-1]) if not pd.isna(signal_line.iloc[-1]) else 0.0,
            'histogram': float(histogram.iloc[-1]) if not pd.isna(histogram.iloc[-1]) else 0.0,
            'macd_series': macd_line.fillna(0).tolist(),
            'signal_series': signal_line.fillna(0).tolist(),
            'histogram_series': histogram.fillna(0).tolist()
        }
    
    def _calculate_moving_averages(self, df: pd.DataFrame) -> Dict:
        """Calculate moving averages"""
        close = df['close']
        sma_20 = close.rolling(window=self.sma_short).mean()
        sma_50 = close.rolling(window=self.sma_long).mean()
        ema_12 = close.ewm(span=12, adjust=False).mean()
        ema_26 = close.ewm(span=26, adjust=False).mean()
        
        return {
            'sma_20': float(sma_20.iloc[-1]) if not pd.isna(sma_20.iloc[-1]) else float(close.iloc[-1]),
            'sma_50': float(sma_50.iloc[-1]) if not pd.isna(sma_50.iloc[-1]) else float(close.iloc[-1]),
            'ema_12': float(ema_12.iloc[-1]) if not pd.isna(ema_12.iloc[-1]) else float(close.iloc[-1]),
            'ema_26': float(ema_26.iloc[-1]) if not pd.isna(ema_26.iloc[-1]) else float(close.iloc[-1]),
            'sma_20_series': sma_20.fillna(method='bfill').tolist(),
            'sma_50_series': sma_50.fillna(method='bfill').tolist()
        }
    
    def _calculate_bollinger_bands(self, df: pd.DataFrame) -> Dict:
        """Calculate Bollinger Bands"""
        close = df['close']
        sma = close.rolling(window=self.bb_period).mean()
        std = close.rolling(window=self.bb_period).std()
        upper = sma + (std * self.bb_std)
        lower = sma - (std * self.bb_std)
        
        return {
            'upper': float(upper.iloc[-1]) if not pd.isna(upper.iloc[-1]) else float(close.iloc[-1]),
            'middle': float(sma.iloc[-1]) if not pd.isna(sma.iloc[-1]) else float(close.iloc[-1]),
            'lower': float(lower.iloc[-1]) if not pd.isna(lower.iloc[-1]) else float(close.iloc[-1]),
            'upper_series': upper.fillna(method='bfill').tolist(),
            'lower_series': lower.fillna(method='bfill').tolist()
        }
    
    def _calculate_stochastic(self, df: pd.DataFrame) -> Dict:
        """Calculate Stochastic Oscillator"""
        high = df['high']
        low = df['low']
        close = df['close']
        
        lowest_low = low.rolling(window=self.stoch_period).min()
        highest_high = high.rolling(window=self.stoch_period).max()
        
        k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
        d_percent = k_percent.rolling(window=3).mean()
        
        return {
            'k': float(k_percent.iloc[-1]) if not pd.isna(k_percent.iloc[-1]) else 50.0,
            'd': float(d_percent.iloc[-1]) if not pd.isna(d_percent.iloc[-1]) else 50.0,
            'k_series': k_percent.fillna(50).tolist(),
            'd_series': d_percent.fillna(50).tolist()
        }
    
    def _calculate_atr(self, df: pd.DataFrame) -> Dict:
        """Calculate Average True Range"""
        high = df['high']
        low = df['low']
        close = df['close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=self.atr_period).mean()
        
        current_price = float(close.iloc[-1])
        atr_value = float(atr.iloc[-1]) if not pd.isna(atr.iloc[-1]) else 0.0
        atr_percent = (atr_value / current_price * 100) if current_price > 0 else 0.0
        
        return {
            'value': atr_value,
            'percent': atr_percent,
            'series': atr.fillna(0).tolist()
        }
    
    def _calculate_volume_analysis(self, df: pd.DataFrame) -> Dict:
        """Calculate volume metrics"""
        volume = df['volume']
        close = df['close']
        
        current_volume = int(volume.iloc[-1]) if not pd.isna(volume.iloc[-1]) else 0
        avg_volume_20 = float(volume.rolling(window=20).mean().iloc[-1]) if len(volume) >= 20 else current_volume
        volume_ratio = current_volume / avg_volume_20 if avg_volume_20 > 0 else 1.0
        
        value_traded = current_volume * close.iloc[-1]
        avg_value_traded_20 = float((volume * close).rolling(window=20).mean().iloc[-1]) if len(df) >= 20 else value_traded
        
        return {
            'current': current_volume,
            'average_20': avg_volume_20,
            'ratio': volume_ratio,
            'value_traded': value_traded,
            'avg_value_traded_20': avg_value_traded_20
        }
    
    def _calculate_support_resistance(self, df: pd.DataFrame) -> Dict:
        """Calculate support and resistance levels using local extrema"""
        if len(df) < 50:
            return {'supports': [], 'resistances': []}
        
        close = df['close'].values
        high = df['high'].values
        low = df['low'].values
        
        # Calculate ATR for prominence filter
        atr = self._calculate_atr(df)['value']
        if atr == 0:
            atr = close[-1] * 0.02  # Fallback to 2%
        
        window = min(50, len(df) // 2)
        supports = []
        resistances = []
        
        # Find local minima (supports) and maxima (resistances)
        for i in range(window, len(df) - window):
            # Support (local minimum)
            if low[i] == min(low[i-window:i+window+1]) and (low[i] - min(low[i-window:i])) <= atr * 1.0:
                supports.append((i, float(low[i])))
            
            # Resistance (local maximum)
            if high[i] == max(high[i-window:i+window+1]) and (max(high[i-window:i]) - high[i]) <= atr * 1.0:
                resistances.append((i, float(high[i])))
        
        # Cluster nearby levels (within 0.6%)
        current_price = float(close[-1])
        cluster_tolerance = current_price * 0.006
        
        def cluster_levels(levels):
            if not levels:
                return []
            clustered = []
            levels_sorted = sorted(levels, key=lambda x: x[1])
            for idx, price in levels_sorted:
                if not clustered or abs(price - clustered[-1][1]) > cluster_tolerance:
                    clustered.append((idx, price))
            return sorted(clustered, key=lambda x: x[1])[-2:]  # Nearest two
        
        supports_clustered = cluster_levels(supports)
        resistances_clustered = cluster_levels(resistances)
        
        return {
            'supports': [{'index': s[0], 'price': s[1]} for s in supports_clustered],
            'resistances': [{'index': r[0], 'price': r[1]} for r in resistances_clustered]
        }
    
    def _calculate_price_action(self, df: pd.DataFrame) -> Dict:
        """Calculate price action metrics"""
        close = df['close']
        current_price = float(close.iloc[-1])
        
        # Recent trend (5 days)
        if len(df) >= 5:
            price_5d_ago = float(close.iloc[-5])
            change_5d = ((current_price - price_5d_ago) / price_5d_ago) * 100
        else:
            change_5d = 0.0
        
        # 52-week range
        high_52w = float(df['high'].tail(252).max()) if len(df) >= 252 else float(df['high'].max())
        low_52w = float(df['low'].tail(252).min()) if len(df) >= 252 else float(df['low'].min())
        
        range_52w = high_52w - low_52w
        position_52w = ((current_price - low_52w) / range_52w * 100) if range_52w > 0 else 50.0
        
        # Current change
        if len(df) >= 2:
            prev_close = float(close.iloc[-2])
            change = current_price - prev_close
            change_percent = (change / prev_close) * 100 if prev_close > 0 else 0.0
        else:
            change = 0.0
            change_percent = 0.0
        
        return {
            'current_price': current_price,
            'change': change,
            'change_percent': change_percent,
            'change_5d_percent': change_5d,
            'high_52w': high_52w,
            'low_52w': low_52w,
            'position_52w': position_52w
        }
    
    def _calculate_liquidity_gates(self, df: pd.DataFrame) -> Dict:
        """Calculate liquidity gates"""
        volume = df['volume']
        close = df['close']
        
        if len(df) < 20:
            return {
                'avg_value_traded_20': 0,
                'avg_value_traded_20_millions': 0,
                'avg_value_traded_ok': False,
                'min_threshold_millions': config.LIQUIDITY_THRESHOLD_OTHER / 1_000_000
            }
        
        value_traded = (volume * close).tail(20)
        avg_value_traded_20 = float(value_traded.mean())
        avg_value_traded_20_millions = avg_value_traded_20 / 1_000_000
        
        # Determine threshold (blue chip vs other)
        # For NYSE, consider market cap > $10B as blue chip
        threshold = config.LIQUIDITY_THRESHOLD_BLUE_CHIP
        threshold_millions = threshold / 1_000_000
        
        avg_value_traded_ok = avg_value_traded_20 >= threshold
        
        return {
            'avg_value_traded_20': avg_value_traded_20,
            'avg_value_traded_20_millions': avg_value_traded_20_millions,
            'avg_value_traded_ok': avg_value_traded_ok,
            'min_threshold_millions': threshold_millions
        }

