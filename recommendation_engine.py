"""
Recommendation Engine - Generates BUY/SELL recommendations with confidence scores
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
import config

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """Generates trading recommendations based on composite scoring"""
    
    def __init__(self, ml_model=None):
        self.ml_model = ml_model  # Optional ML model for edge scoring
        self.score_history = {}  # For EWMA smoothing
    
    def generate_recommendation(self, indicators: Dict, patterns: Dict, 
                               news_sentiment: Dict, price_action: Dict,
                               stock_info: Dict) -> Dict:
        """
        Generate recommendation with composite scoring
        
        Args:
            indicators: Technical indicators dict
            patterns: Detected patterns dict
            news_sentiment: News sentiment dict
            price_action: Price action metrics
            stock_info: Stock information
            
        Returns:
            Recommendation dict with confidence, scores, etc.
        """
        try:
            # Calculate component scores
            technical_score = self._score_technical(indicators, price_action)
            pattern_score = self._score_patterns(patterns)
            news_score = self._score_news(news_sentiment)
            price_score = self._score_price_action(price_action, indicators)
            
            # Apply clamps
            technical_score = np.clip(technical_score, -60, 60)
            pattern_score = self._clamp_pattern_score(pattern_score, patterns)
            news_score = np.clip(news_score, -10, 10)
            price_score = np.clip(price_score, -20, 20)
            
            # Apply EWMA smoothing
            symbol = stock_info.get('shortName', 'UNKNOWN')
            technical_score = self._apply_ewma(symbol, 'technical', technical_score, half_life=2)
            pattern_score = self._apply_ewma(symbol, 'pattern', pattern_score, half_life=2)
            news_score = self._apply_ewma(symbol, 'news', news_score, half_life=3)
            price_score = self._apply_ewma(symbol, 'price', price_score, half_life=2)
            
            # Composite score with regime-aware weights
            weights = self._get_regime_weights(indicators)
            composite_score = (
                technical_score * weights['technical'] +
                pattern_score * weights['patterns'] +
                news_score * weights['news'] +
                price_score * weights['price_action']
            )
            
            # ML adjustment (if enabled)
            if self.ml_model and config.ML_ENABLED:
                ml_edge = self._get_ml_edge_score(indicators, patterns, composite_score)
                if ml_edge is not None:
                    # Adjust confidence based on ML edge
                    composite_score = composite_score * (1 + ml_edge * 0.1)  # 10% adjustment max
            
            # Determine recommendation
            recommendation = self._determine_recommendation(composite_score)
            confidence = self._calculate_confidence(composite_score, indicators, patterns)
            
            # Check liquidity gates
            liquidity_ok = indicators.get('liquidity_gates', {}).get('avg_value_traded_ok', False)
            
            # Force HOLD if liquidity gate failed
            if not liquidity_ok:
                recommendation = 'HOLD'
                confidence = 0
            
            # Position sizing
            position_size = self._calculate_position_size(recommendation)
            
            # Target and stop loss
            current_price = price_action.get('current_price', 0)
            atr = indicators.get('atr', {}).get('value', current_price * 0.02)
            atr_percent = indicators.get('atr', {}).get('percent', 2.0)
            
            target_price, stop_loss, take_profit = self._calculate_targets_stops(
                current_price, atr, atr_percent, recommendation
            )
            
            # Top contributors
            top_contributors = self._get_top_contributors(
                technical_score, pattern_score, news_score, price_score,
                indicators, patterns, price_action
            )
            
            # Reasoning
            reasoning = self._generate_reasoning(
                recommendation, technical_score, pattern_score, patterns, indicators
            )
            
            return {
                'recommendation': recommendation,
                'confidence': round(confidence, 1),
                'composite_score': round(composite_score, 2),
                'position_size': position_size,
                'risk_level': self._assess_risk_level(indicators, patterns),
                'reasoning': reasoning,
                'top_contributors': top_contributors,
                'target_price': round(target_price, 2) if target_price else None,
                'stop_loss': round(stop_loss, 2) if stop_loss else None,
                'take_profit': round(take_profit, 2) if take_profit else None,
                'component_scores': {
                    'technical': round(technical_score, 2),
                    'patterns': round(pattern_score, 2),
                    'news_sentiment': round(news_score, 2),
                    'price_action': round(price_score, 2)
                },
                'gates_passed': {
                    'liquidity': liquidity_ok,
                    'data_source': 'yfinance',
                    'is_demo': False
                },
                'regime_weights': weights,
                'enabled': liquidity_ok
            }
            
        except Exception as e:
            logger.error(f"Error generating recommendation: {str(e)}")
            return {
                'recommendation': 'HOLD',
                'confidence': 0,
                'composite_score': 0,
                'reasoning': [f'Error: {str(e)}']
            }
    
    def _score_technical(self, indicators: Dict, price_action: Dict) -> float:
        """Score technical indicators"""
        score = 0.0
        
        # RSI
        rsi = indicators.get('rsi', {}).get('value', 50)
        sma20 = indicators.get('moving_averages', {}).get('sma_20', 0)
        sma50 = indicators.get('moving_averages', {}).get('sma_50', 0)
        current_price = price_action.get('current_price', 0)
        
        if rsi < 30:
            score += 20
        elif 30 <= rsi < 50:
            if current_price > sma20 and sma20 > sma50:
                score += 10
            else:
                score += 10
        elif 50 <= rsi < 70:
            if current_price > sma20 and sma20 > sma50:
                score += 10
            elif current_price > sma50:
                score += 5
            else:
                score += 5
        elif rsi > 70:
            if current_price > sma20 and sma20 > sma50:
                score -= 5
            else:
                score -= 20
        
        # MACD
        macd_hist = indicators.get('macd', {}).get('histogram', 0)
        macd_line = indicators.get('macd', {}).get('macd', 0)
        signal_line = indicators.get('macd', {}).get('signal', 0)
        
        if macd_hist > 0:
            score += 15
        else:
            score -= 15
        
        if macd_line > signal_line:
            score += 10
        else:
            score -= 10
        
        # Moving Averages
        if current_price > sma20:
            score += 10
        else:
            score -= 10
        
        if current_price > sma50:
            score += 15
        else:
            score -= 15
        
        # Bollinger Bands
        bb_upper = indicators.get('bollinger_bands', {}).get('upper', current_price)
        bb_lower = indicators.get('bollinger_bands', {}).get('lower', current_price)
        
        if current_price < bb_lower:
            score += 10
        elif current_price > bb_upper:
            score -= 10
        
        # Stochastic
        stoch_k = indicators.get('stochastic', {}).get('k', 50)
        if stoch_k < 20:
            score += 10
        elif stoch_k > 80:
            score -= 10
        
        # Volume
        volume_ratio = indicators.get('volume', {}).get('ratio', 1.0)
        if volume_ratio > 1.2:
            score += 10
        elif volume_ratio < 0.8:
            score -= 5
        
        return score
    
    def _score_patterns(self, patterns: Dict) -> float:
        """Score detected patterns"""
        score = 0.0
        
        # Hammers
        hammers = patterns.get('hammers', [])
        for hammer in hammers:
            if hammer.get('validated', False):
                strength = hammer.get('strength', 50)
                score += min(15, strength / 100 * 15)
                if hammer.get('volume_z', 0) >= 1.5:
                    score *= 1.5  # Volume confirmation bonus
        
        # Elliott Impulses
        impulses = patterns.get('elliott_impulses', [])
        for impulse in impulses:
            quality = impulse.get('quality_score', 0)
            strength = impulse.get('strength', 0)
            if quality >= config.ELLIOTT_MIN_QUALITY and strength >= config.ELLIOTT_MIN_STRENGTH:
                score += 10 * quality
                if impulse.get('wave3_volume_expansion', False):
                    score *= 1.3
        
        # Smart Money
        smart_money = patterns.get('smart_money', [])
        for sm in smart_money:
            if sm.get('is_still_opportunity', False):
                score += sm.get('score', 0)
        
        # ABC Corrections
        abc = patterns.get('abc_corrections', [])
        for correction in abc:
            if correction.get('type') == 'bullish_correction':
                score += 8
            else:
                score -= 8
        
        return score
    
    def _clamp_pattern_score(self, score: float, patterns: Dict) -> float:
        """Apply pattern score clamp based on volume/SM"""
        # Check for volume confirmation
        hammers = patterns.get('hammers', [])
        volume_confirmed = any(h.get('volume_z', 0) >= 1.5 for h in hammers)
        
        # Check for Smart Money
        smart_money = patterns.get('smart_money', [])
        has_smart_money = any(sm.get('is_still_opportunity', False) for sm in smart_money)
        
        if has_smart_money:
            return np.clip(score, -30, 40)
        elif volume_confirmed:
            return np.clip(score, -25, 25)
        else:
            return np.clip(score, -20, 20)
    
    def _score_news(self, news_sentiment: Dict) -> float:
        """Score news sentiment"""
        if not news_sentiment or news_sentiment.get('total_articles', 0) < 3:
            return 0.0
        
        sentiment_score = news_sentiment.get('sentiment_score', 0)
        return np.clip(sentiment_score, -10, 10)
    
    def _score_price_action(self, price_action: Dict, indicators: Dict) -> float:
        """Score price action"""
        score = 0.0
        
        # Recent trend
        change_5d = price_action.get('change_5d_percent', 0)
        if change_5d > 2:
            score += 30
        elif change_5d > 0:
            score += 15
        elif change_5d < -2:
            score -= 30
        elif change_5d < 0:
            score -= 15
        
        # Support/Resistance position
        current_price = price_action.get('current_price', 0)
        supports = indicators.get('support_resistance', {}).get('supports', [])
        resistances = indicators.get('support_resistance', {}).get('resistances', [])
        
        if supports:
            nearest_support = max(s['price'] for s in supports if s['price'] < current_price)
            if nearest_support:
                range_pct = ((current_price - nearest_support) / current_price) * 100
                if range_pct < 2:
                    score += 20
        
        if resistances:
            nearest_resistance = min(r['price'] for r in resistances if r['price'] > current_price)
            if nearest_resistance:
                range_pct = ((nearest_resistance - current_price) / current_price) * 100
                if range_pct < 2:
                    score -= 20
        
        # 52-week position
        position_52w = price_action.get('position_52w', 50)
        if position_52w < 20:
            score += 15
        elif position_52w > 80:
            score -= 15
        
        return score
    
    def _get_regime_weights(self, indicators: Dict) -> Dict:
        """Get regime-aware weights"""
        # Simple regime detection
        atr_percent = indicators.get('atr', {}).get('percent', 2.0)
        sma20 = indicators.get('moving_averages', {}).get('sma_20', 0)
        sma50 = indicators.get('moving_averages', {}).get('sma_50', 0)
        
        # Risk-Off: High volatility, downtrend
        if atr_percent > 3.5 and sma20 < sma50:
            return {
                'technical': 0.50,
                'patterns': 0.15,
                'news': 0.10,
                'price_action': 0.25
            }
        # Risk-On: Normal conditions
        else:
            return {
                'technical': config.WEIGHT_TECHNICAL,
                'patterns': config.WEIGHT_PATTERNS,
                'news': config.WEIGHT_NEWS,
                'price_action': config.WEIGHT_PRICE_ACTION
            }
    
    def _apply_ewma(self, symbol: str, component: str, new_score: float, half_life: float) -> float:
        """Apply EWMA smoothing"""
        key = f"{symbol}:{component}"
        
        if key not in self.score_history:
            self.score_history[key] = []
        
        history = self.score_history[key]
        
        if not history:
            history.append(new_score)
            return new_score
        
        alpha = 1 - np.exp(-np.log(2) / half_life)
        smoothed = alpha * new_score + (1 - alpha) * history[-1]
        
        history.append(smoothed)
        if len(history) > 10:
            history.pop(0)
        
        return smoothed
    
    def _get_ml_edge_score(self, indicators: Dict, patterns: Dict, composite_score: float) -> Optional[float]:
        """Get ML-based edge score adjustment"""
        if not self.ml_model:
            return None
        
        try:
            # Extract features for ML model
            features = self._extract_ml_features(indicators, patterns, composite_score)
            
            # Predict probability of positive return
            prob_positive = self.ml_model.predict_proba([features])[0][1]
            
            # Convert to edge score (-1 to 1)
            edge_score = (prob_positive - 0.5) * 2
            
            return edge_score
        except Exception as e:
            logger.debug(f"ML edge score calculation failed: {str(e)}")
            return None
    
    def _extract_ml_features(self, indicators: Dict, patterns: Dict, composite_score: float) -> List[float]:
        """Extract features for ML model"""
        features = [
            indicators.get('rsi', {}).get('value', 50),
            indicators.get('macd', {}).get('histogram', 0),
            indicators.get('atr', {}).get('percent', 2.0),
            len(patterns.get('hammers', [])),
            len(patterns.get('elliott_impulses', [])),
            len(patterns.get('smart_money', [])),
            composite_score
        ]
        return features
    
    def _determine_recommendation(self, composite_score: float) -> str:
        """Determine recommendation from composite score"""
        if composite_score >= config.STRONG_BUY_THRESHOLD:
            return 'STRONG_BUY'
        elif composite_score >= config.BUY_THRESHOLD:
            return 'BUY'
        elif composite_score <= config.STRONG_SELL_THRESHOLD:
            return 'STRONG_SELL'
        elif composite_score <= config.SELL_THRESHOLD:
            return 'SELL'
        else:
            return 'HOLD'
    
    def _calculate_confidence(self, composite_score: float, indicators: Dict, patterns: Dict) -> float:
        """Calculate confidence score"""
        base_confidence = 45
        
        # Adjust based on composite score
        if abs(composite_score) > 30:
            base_confidence += min(30, abs(composite_score) - 30) / 2
        
        # Boost for strong patterns
        smart_money = patterns.get('smart_money', [])
        if any(sm.get('is_still_opportunity', False) for sm in smart_money):
            base_confidence += 10
        
        # Reduce for low liquidity
        liquidity_ok = indicators.get('liquidity_gates', {}).get('avg_value_traded_ok', False)
        if not liquidity_ok:
            base_confidence = 0
        
        return min(95, max(0, base_confidence))
    
    def _calculate_position_size(self, recommendation: str) -> float:
        """Calculate position size multiplier"""
        multipliers = {
            'STRONG_BUY': 1.0,
            'BUY': 0.5,
            'HOLD': 0.0,
            'SELL': -0.5,
            'STRONG_SELL': -1.0
        }
        return multipliers.get(recommendation, 0.0)
    
    def _calculate_targets_stops(self, current_price: float, atr: float, 
                                atr_percent: float, recommendation: str) -> Tuple[float, float, float]:
        """Calculate target prices and stop loss"""
        if recommendation in ['HOLD', 'SELL', 'STRONG_SELL']:
            return None, None, None
        
        # Volatility-tiered stops
        if atr_percent < 2.0:
            stop_multiplier = 1.2
        elif atr_percent < 4.0:
            stop_multiplier = 1.5
        else:
            stop_multiplier = 1.8
        
        stop_loss = current_price - (atr * stop_multiplier)
        target_price = current_price + (atr * 2.5)
        take_profit = current_price + (atr * 3.5)
        
        return target_price, stop_loss, take_profit
    
    def _get_top_contributors(self, tech_score: float, pattern_score: float,
                              news_score: float, price_score: float,
                              indicators: Dict, patterns: Dict, price_action: Dict) -> List[Dict]:
        """Get top 3 contributors to recommendation"""
        contributors = []
        
        # Technical contributors
        rsi = indicators.get('rsi', {}).get('value', 50)
        macd_hist = indicators.get('macd', {}).get('histogram', 0)
        contributors.append({
            'factor': 'RSI',
            'value': f'{rsi:.1f}',
            'contribution': int(abs(tech_score) * 0.2),
            'explanation': f'RSI {rsi:.1f} indicating momentum'
        })
        
        contributors.append({
            'factor': 'MACD',
            'value': f'{macd_hist:.2f}',
            'contribution': int(abs(tech_score) * 0.25),
            'explanation': f'MACD histogram {macd_hist:.2f}'
        })
        
        # Pattern contributors
        if patterns.get('smart_money'):
            contributors.append({
                'factor': 'Smart Money',
                'value': 'Active',
                'contribution': int(abs(pattern_score) * 0.3),
                'explanation': 'Smart money entry point detected'
            })
        
        # Price action
        position_52w = price_action.get('position_52w', 50)
        contributors.append({
            'factor': 'Price Position',
            'value': f'{position_52w:.0f}%',
            'contribution': int(abs(price_score) * 0.3),
            'explanation': f'Price at {position_52w:.0f}% of 52-week range'
        })
        
        # Sort by contribution and return top 3
        contributors.sort(key=lambda x: x['contribution'], reverse=True)
        return contributors[:3]
    
    def _generate_reasoning(self, recommendation: str, tech_score: float,
                           pattern_score: float, patterns: Dict, indicators: Dict) -> List[str]:
        """Generate human-readable reasoning"""
        reasoning = []
        
        if tech_score > 20:
            reasoning.append('Strong bullish technical indicators')
        elif tech_score < -20:
            reasoning.append('Bearish technical indicators')
        
        hammers = patterns.get('hammers', [])
        if hammers:
            reasoning.append(f'{len(hammers)} hammer pattern(s) detected (bullish reversal signal)')
        
        smart_money = patterns.get('smart_money', [])
        if smart_money:
            reasoning.append('Smart money entry point identified')
        
        if pattern_score > 10:
            reasoning.append('Strong pattern confirmation')
        
        if not reasoning:
            reasoning.append('Mixed signals, holding position')
        
        return reasoning
    
    def _assess_risk_level(self, indicators: Dict, patterns: Dict) -> str:
        """Assess risk level"""
        risk_factors = 0
        
        atr_percent = indicators.get('atr', {}).get('percent', 2.0)
        if atr_percent > 4.0:
            risk_factors += 1
        
        volume_ratio = indicators.get('volume', {}).get('ratio', 1.0)
        if volume_ratio < 0.5:
            risk_factors += 1
        
        if not patterns.get('smart_money'):
            risk_factors += 1
        
        position_52w = indicators.get('price_action', {}).get('position_52w', 50)
        if position_52w > 90 or position_52w < 10:
            risk_factors += 1
        
        if risk_factors == 0:
            return 'LOW'
        elif risk_factors <= 2:
            return 'MEDIUM'
        else:
            return 'HIGH'

