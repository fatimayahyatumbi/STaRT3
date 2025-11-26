"""
Pattern Recognition Module - Detects chart patterns (Elliott Waves, Hammers, ABC, Smart Money)
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
import time
import config

logger = logging.getLogger(__name__)


class PatternRecognizer:
    """Detects chart patterns with timeout protection"""
    
    def __init__(self):
        self.timeout = config.PATTERN_TIMEOUT
        self.max_bars = config.PATTERN_MAX_BARS
        self.min_strength = config.ELLIOTT_MIN_STRENGTH
        self.min_quality = config.ELLIOTT_MIN_QUALITY
    
    def get_all_patterns(self, df: pd.DataFrame, max_time: float = None) -> Dict:
        """
        Detects all patterns with timeout protection
        
        Args:
            df: DataFrame with OHLCV data
            max_time: Maximum time allowed (seconds)
            
        Returns:
            Dict with detected patterns
        """
        if df is None or df.empty or len(df) < 20:
            return {
                'hammers': [],
                'elliott_impulses': [],
                'abc_corrections': [],
                'smart_money': []
            }
        
        start_time = time.time()
        timeout = max_time or self.timeout
        
        # Limit data size for performance
        df_limited = df.tail(self.max_bars).copy() if len(df) > self.max_bars else df.copy()
        df_limited = df_limited.sort_values('date').reset_index(drop=True)
        
        patterns = {
            'hammers': [],
            'elliott_impulses': [],
            'abc_corrections': [],
            'smart_money': []
        }
        
        try:
            # Hammers (always fast, < 0.5s)
            if time.time() - start_time < timeout * 0.9:
                patterns['hammers'] = self._detect_hammers(df_limited)
            
            # Elliott Waves (60% of timeout budget)
            if time.time() - start_time < timeout * 0.6:
                patterns['elliott_impulses'] = self._detect_elliott_waves(df_limited, start_time, timeout * 0.6)
            
            # ABC Corrections (40% of timeout budget)
            if time.time() - start_time < timeout * 0.4:
                patterns['abc_corrections'] = self._detect_abc_corrections(df_limited)
            
            # Smart Money (20% of timeout budget, most time-consuming)
            if time.time() - start_time < timeout * 0.2:
                patterns['smart_money'] = self._detect_smart_money(df_limited, patterns['elliott_impulses'])
            
        except Exception as e:
            logger.error(f"Error in pattern detection: {str(e)}")
        
        elapsed = time.time() - start_time
        if elapsed > timeout * 0.8:
            logger.warning(f"Pattern detection took {elapsed:.2f}s (timeout: {timeout}s)")
        
        return patterns
    
    def _detect_hammers(self, df: pd.DataFrame) -> List[Dict]:
        """Detect hammer patterns"""
        hammers = []
        
        if len(df) < 3:
            return hammers
        
        close = df['close'].values
        open_price = df['open'].values
        high = df['high'].values
        low = df['low'].values
        volume = df['volume'].values
        
        for i in range(1, len(df) - 1):
            try:
                body = abs(close[i] - open_price[i])
                total_range = high[i] - low[i]
                
                if total_range == 0:
                    continue
                
                body_ratio = body / total_range
                lower_shadow = min(close[i], open_price[i]) - low[i]
                upper_shadow = high[i] - max(close[i], open_price[i])
                
                lower_shadow_ratio = lower_shadow / total_range if total_range > 0 else 0
                upper_shadow_ratio = upper_shadow / total_range if total_range > 0 else 0
                
                # Hammer criteria
                if (body_ratio <= 0.3 and 
                    lower_shadow_ratio >= 0.6 and 
                    upper_shadow_ratio <= 0.1):
                    
                    # Volume confirmation
                    avg_volume = np.mean(volume[max(0, i-20):i+1])
                    volume_z = (volume[i] - avg_volume) / (np.std(volume[max(0, i-20):i+1]) + 1e-10)
                    
                    # Trend confirmation (price > SMA20)
                    if i >= 20:
                        sma20 = np.mean(close[i-20:i+1])
                        trend_confirmed = close[i] > sma20
                    else:
                        trend_confirmed = True
                    
                    strength = 50
                    if trend_confirmed:
                        strength += 25
                    if volume_z >= 1.5:
                        strength = min(100, int(strength * 1.5))
                    
                    hammers.append({
                        'date': str(df.iloc[i]['date']),
                        'price': float(close[i]),
                        'strength': strength,
                        'trend': 'bullish' if trend_confirmed else 'neutral',
                        'validated': trend_confirmed,
                        'volume_z': float(volume_z)
                    })
            except Exception as e:
                logger.debug(f"Error detecting hammer at index {i}: {str(e)}")
                continue
        
        return hammers[-5:]  # Return last 5 hammers
    
    def _detect_elliott_waves(self, df: pd.DataFrame, start_time: float, timeout: float) -> List[Dict]:
        """Detect Elliott Wave impulses (1-2-3-4-5)"""
        impulses = []
        
        if len(df) < 30:
            return impulses
        
        try:
            # Find swing points using ZigZag
            swing_points = self._find_zigzag_swings(df)
            
            if len(swing_points) < 5:
                return impulses
            
            # Calculate ATR for threshold
            atr = self._calculate_atr_simple(df)
            current_price = float(df['close'].iloc[-1])
            zigzag_threshold = max(current_price * 0.03, atr * 2)
            
            # Search for 5-wave pattern: up-down-up-down-up
            for i in range(len(swing_points) - 4):
                if time.time() - start_time > timeout:
                    break
                
                try:
                    wave1_start = swing_points[i]
                    wave1_end = swing_points[i + 1]
                    wave2_end = swing_points[i + 2]
                    wave3_end = swing_points[i + 3]
                    wave4_end = swing_points[i + 4]
                    wave5_end = swing_points[i + 4] if i + 4 < len(swing_points) else len(df) - 1
                    
                    # Validate pattern
                    if self._validate_elliott_pattern(df, wave1_start, wave1_end, wave2_end, 
                                                      wave3_end, wave4_end, wave5_end):
                        impulse = self._build_elliott_impulse(df, wave1_start, wave1_end, wave2_end,
                                                              wave3_end, wave4_end, wave5_end)
                        if impulse:
                            impulses.append(impulse)
                except Exception as e:
                    logger.debug(f"Error validating Elliott pattern: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error in Elliott wave detection: {str(e)}")
        
        return impulses[-3:]  # Return last 3 impulses
    
    def _find_zigzag_swings(self, df: pd.DataFrame) -> List[int]:
        """Find swing points using ZigZag algorithm"""
        if len(df) < 10:
            return []
        
        close = df['close'].values
        high = df['high'].values
        low = df['low'].values
        
        # Calculate ATR
        atr = self._calculate_atr_simple(df)
        current_price = float(close[-1])
        threshold = max(current_price * 0.03, atr * 2)
        
        swings = [0]  # Start with first point
        direction = None  # 1 for up, -1 for down
        
        for i in range(1, len(df) - 1):
            if direction is None:
                # Determine initial direction
                if close[i] > close[swings[-1]] + threshold:
                    direction = 1
                    swings.append(i)
                elif close[i] < close[swings[-1]] - threshold:
                    direction = -1
                    swings.append(i)
            else:
                if direction == 1:
                    # Looking for peak
                    if high[i] > high[swings[-1]]:
                        swings[-1] = i
                    elif close[i] < close[swings[-1]] - threshold:
                        direction = -1
                        swings.append(i)
                else:
                    # Looking for trough
                    if low[i] < low[swings[-1]]:
                        swings[-1] = i
                    elif close[i] > close[swings[-1]] + threshold:
                        direction = 1
                        swings.append(i)
        
        swings.append(len(df) - 1)  # End with last point
        return swings
    
    def _calculate_atr_simple(self, df: pd.DataFrame) -> float:
        """Simple ATR calculation"""
        if len(df) < 14:
            return float(df['close'].iloc[-1] * 0.02)
        
        high = df['high'].values
        low = df['low'].values
        close = df['close'].values
        
        tr1 = high[1:] - low[1:]
        tr2 = np.abs(high[1:] - close[:-1])
        tr3 = np.abs(low[1:] - close[:-1])
        tr = np.maximum(tr1, np.maximum(tr2, tr3))
        atr = np.mean(tr[-14:])
        
        return float(atr)
    
    def _validate_elliott_pattern(self, df: pd.DataFrame, w1_start: int, w1_end: int, 
                                  w2_end: int, w3_end: int, w4_end: int, w5_end: int) -> bool:
        """Validate Elliott Wave pattern rules"""
        close = df['close'].values
        low = df['low'].values
        high = df['high'].values
        
        wave1_move = close[w1_end] - close[w1_start]
        wave2_move = close[w2_end] - close[w1_end]
        wave3_move = close[w3_end] - close[w2_end]
        wave4_move = close[w4_end] - close[w3_end]
        wave5_move = close[w5_end] - close[w4_end]
        
        # Wave 2 < 100% retrace of Wave 1
        if abs(wave2_move) >= abs(wave1_move):
            return False
        
        # Wave 3 not shortest
        if abs(wave3_move) <= abs(wave1_move) and abs(wave3_move) <= abs(wave5_move):
            return False
        
        # Wave 4 no overlap with Wave 1
        if wave4_move < 0 and low[w4_end] < close[w1_end]:
            return False
        
        return True
    
    def _build_elliott_impulse(self, df: pd.DataFrame, w1_start: int, w1_end: int,
                               w2_end: int, w3_end: int, w4_end: int, w5_end: int) -> Optional[Dict]:
        """Build Elliott impulse dictionary"""
        try:
            close = df['close'].values
            volume = df['volume'].values
            
            wave_points = [
                float(close[w1_start]),
                float(close[w1_end]),
                float(close[w2_end]),
                float(close[w3_end]),
                float(close[w4_end]),
                float(close[w5_end])
            ]
            
            total_move = ((close[w5_end] - close[w1_start]) / close[w1_start]) * 100
            
            # Calculate strength
            strength = min(100, int(abs(total_move) * 2))
            
            # Quality score
            quality_score = 0.5
            if strength >= 30:
                quality_score += 0.2
            if len(df) >= 50:
                quality_score += 0.1
            
            # Volume expansion on Wave 3
            wave3_volume = np.mean(volume[w2_end:w3_end+1]) if w3_end > w2_end else volume[w3_end]
            wave1_volume = np.mean(volume[w1_start:w1_end+1]) if w1_end > w1_start else volume[w1_end]
            volume_expansion = wave3_volume > wave1_volume * 1.2
            
            if quality_score >= self.min_quality and strength >= self.min_strength:
                return {
                    'start_date': str(df.iloc[w1_start]['date']),
                    'wave_points': wave_points,
                    'strength': strength,
                    'quality_score': round(quality_score, 2),
                    'total_move': round(total_move, 2),
                    'wave3_volume_expansion': volume_expansion,
                    'wave1_start_idx': w1_start,
                    'wave1_end_idx': w1_end,
                    'wave2_end_idx': w2_end,
                    'wave3_end_idx': w3_end,
                    'wave4_end_idx': w4_end,
                    'wave5_end_idx': w5_end
                }
        except Exception as e:
            logger.debug(f"Error building Elliott impulse: {str(e)}")
        
        return None
    
    def _detect_abc_corrections(self, df: pd.DataFrame) -> List[Dict]:
        """Detect ABC correction patterns"""
        corrections = []
        
        if len(df) < 15:
            return corrections
        
        try:
            swing_points = self._find_zigzag_swings(df)
            
            if len(swing_points) < 3:
                return corrections
            
            close = df['close'].values
            
            # Look for down-up-down pattern (ABC correction)
            for i in range(len(swing_points) - 2):
                a_start = swing_points[i]
                b_end = swing_points[i + 1]
                c_end = swing_points[i + 2] if i + 2 < len(swing_points) else len(df) - 1
                
                wave_a = close[b_end] - close[a_start]
                wave_b = close[c_end] - close[b_end]
                
                # Check if it's a correction (A down, B up, C down)
                if wave_a < 0 and wave_b > 0 and (close[c_end] < close[b_end]):
                    retrace_b = abs(wave_b) / abs(wave_a) if wave_a != 0 else 0
                    
                    if 0.3 <= retrace_b <= 0.8:
                        corrections.append({
                            'start_date': str(df.iloc[a_start]['date']),
                            'A': float(close[a_start]),
                            'B': float(close[b_end]),
                            'C': float(close[c_end]),
                            'is_active': c_end == len(df) - 1,
                            'type': 'bullish_correction' if close[c_end] > close[a_start] else 'bearish_correction'
                        })
        except Exception as e:
            logger.error(f"Error detecting ABC corrections: {str(e)}")
        
        return corrections[-3:]  # Return last 3
    
    def _detect_smart_money(self, df: pd.DataFrame, elliott_impulses: List[Dict]) -> List[Dict]:
        """Detect Smart Money entry points (end of Wave 2)"""
        smart_money_signals = []
        
        if not elliott_impulses or len(df) < 50:
            return smart_money_signals
        
        try:
            close = df['close'].values
            volume = df['volume'].values
            current_price = float(close[-1])
            
            # Calculate SMA50
            sma50 = np.mean(close[-50:]) if len(close) >= 50 else np.mean(close)
            
            for impulse in elliott_impulses:
                try:
                    w1_start_idx = impulse.get('wave1_start_idx')
                    w1_end_idx = impulse.get('wave1_end_idx')
                    w2_end_idx = impulse.get('wave2_end_idx')
                    
                    if w1_start_idx is None or w1_end_idx is None or w2_end_idx is None:
                        continue
                    
                    wave1_start_price = close[w1_start_idx]
                    wave1_end_price = close[w1_end_idx]
                    wave2_end_price = close[w2_end_idx]
                    
                    # Calculate retracement
                    wave1_move = wave1_end_price - wave1_start_price
                    wave2_move = wave2_end_price - wave1_end_price
                    retracement = abs(wave2_move) / abs(wave1_move) if wave1_move != 0 else 0
                    
                    # Smart Money criteria
                    if 0.40 <= retracement <= 0.65:
                        # Check if current price is within 5% of Wave 2 end
                        price_diff_pct = abs(current_price - wave2_end_price) / wave2_end_price * 100
                        
                        if price_diff_pct <= 5:
                            # Volume check
                            avg_volume_20 = np.mean(volume[-20:])
                            current_volume = volume[-1]
                            volume_ratio = current_volume / avg_volume_20 if avg_volume_20 > 0 else 1.0
                            
                            # Trend check
                            price_above_sma50 = current_price >= sma50
                            
                            # Invalidation check
                            price_above_wave1_start = current_price > wave1_start_price
                            
                            if price_above_sma50 and price_above_wave1_start:
                                confidence = 50
                                if volume_ratio <= 0.8:
                                    confidence += 15
                                if price_above_sma50:
                                    confidence += 10
                                
                                strength = impulse.get('strength', 50)
                                sm_score = min(20, int((strength / 100 * 12) + (confidence / 100 * 8)))
                                
                                smart_money_signals.append({
                                    'entry_price': float(wave2_end_price),
                                    'current_price': current_price,
                                    'price_difference': round(price_diff_pct, 2),
                                    'is_still_opportunity': True,
                                    'confidence': min(95, confidence),
                                    'recommendation': 'BUY',
                                    'rationale': 'Smart money entry point at end of Wave 2',
                                    'wave1_start_price': float(wave1_start_price),
                                    'wave1_end_price': float(wave1_end_price),
                                    'wave2_end_price': float(wave2_end_price),
                                    'score': sm_score
                                })
                except Exception as e:
                    logger.debug(f"Error processing Smart Money signal: {str(e)}")
                    continue
        except Exception as e:
            logger.error(f"Error in Smart Money detection: {str(e)}")
        
        return smart_money_signals


