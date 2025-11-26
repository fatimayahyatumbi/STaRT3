"""
ML Model for Signal Scoring - Trains and uses simple model for edge calculation
"""
import pandas as pd
import numpy as np
import pickle
import os
from typing import Dict, List, Optional, Tuple
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score
import logging
import config

logger = logging.getLogger(__name__)


class SignalMLModel:
    """ML model for predicting signal quality and edge scoring"""
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path or config.ML_MODEL_PATH
        self.model = None
        self.feature_names = [
            'rsi', 'macd_histogram', 'atr_percent', 'hammers_count',
            'elliott_count', 'smart_money_count', 'composite_score'
        ]
        self.load_model()
    
    def load_model(self):
        """Load trained model from disk"""
        try:
            if os.path.exists(self.model_path):
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
                logger.info(f"Loaded ML model from {self.model_path}")
            else:
                logger.info("No existing model found, will train new one")
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            self.model = None
    
    def save_model(self):
        """Save trained model to disk"""
        try:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            with open(self.model_path, 'wb') as f:
                pickle.dump(self.model, f)
            logger.info(f"Saved ML model to {self.model_path}")
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
    
    def train(self, training_data: List[Dict]) -> Dict:
        """
        Train model on historical signals and outcomes
        
        Args:
            training_data: List of dicts with features and outcomes
                Each dict should have:
                - features: Dict with indicator values
                - outcome: 1 for positive return, 0 for negative
                - return_pct: Actual return percentage
        
        Returns:
            Training metrics dict
        """
        if len(training_data) < config.ML_MIN_SAMPLES:
            logger.warning(f"Insufficient training data: {len(training_data)} < {config.ML_MIN_SAMPLES}")
            return {'error': 'Insufficient training data'}
        
        try:
            # Prepare features and labels
            X = []
            y = []
            
            for sample in training_data:
                features = sample.get('features', {})
                outcome = sample.get('outcome', 0)
                
                # Extract features in order
                feature_vector = [
                    features.get('rsi', 50),
                    features.get('macd_histogram', 0),
                    features.get('atr_percent', 2.0),
                    features.get('hammers_count', 0),
                    features.get('elliott_count', 0),
                    features.get('smart_money_count', 0),
                    features.get('composite_score', 0)
                ]
                
                X.append(feature_vector)
                y.append(outcome)
            
            X = np.array(X)
            y = np.array(y)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Train model
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                random_state=42,
                n_jobs=-1
            )
            
            self.model.fit(X_train, y_train)
            
            # Evaluate
            y_pred = self.model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred, zero_division=0)
            recall = recall_score(y_test, y_pred, zero_division=0)
            
            metrics = {
                'accuracy': float(accuracy),
                'precision': float(precision),
                'recall': float(recall),
                'training_samples': len(X_train),
                'test_samples': len(X_test),
                'positive_class_ratio': float(np.mean(y))
            }
            
            # Save model
            self.save_model()
            
            logger.info(f"Model trained: accuracy={accuracy:.3f}, precision={precision:.3f}, recall={recall:.3f}")
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            return {'error': str(e)}
    
    def predict_proba(self, features: List[float]) -> np.ndarray:
        """
        Predict probability of positive return
        
        Args:
            features: Feature vector [rsi, macd_hist, atr_pct, hammers, elliott, smart_money, composite]
        
        Returns:
            Array of probabilities [prob_negative, prob_positive]
        """
        if self.model is None:
            # Return neutral prediction if no model
            return np.array([[0.5, 0.5]])
        
        try:
            features_array = np.array(features).reshape(1, -1)
            proba = self.model.predict_proba(features_array)
            return proba
        except Exception as e:
            logger.error(f"Error in prediction: {str(e)}")
            return np.array([[0.5, 0.5]])
    
    def get_feature_importance(self) -> Dict:
        """Get feature importance from trained model"""
        if self.model is None:
            return {}
        
        try:
            importances = self.model.feature_importances_
            feature_importance = {
                name: float(importance)
                for name, importance in zip(self.feature_names, importances)
            }
            return feature_importance
        except Exception as e:
            logger.error(f"Error getting feature importance: {str(e)}")
            return {}


def prepare_training_sample(indicators: Dict, patterns: Dict, 
                           composite_score: float, actual_return: float,
                           holding_period_days: int) -> Dict:
    """
    Prepare a training sample from analysis results
    
    Args:
        indicators: Technical indicators dict
        patterns: Patterns dict
        composite_score: Composite recommendation score
        actual_return: Actual return percentage (positive or negative)
        holding_period_days: Days held
        
    Returns:
        Training sample dict
    """
    features = {
        'rsi': indicators.get('rsi', {}).get('value', 50),
        'macd_histogram': indicators.get('macd', {}).get('histogram', 0),
        'atr_percent': indicators.get('atr', {}).get('percent', 2.0),
        'hammers_count': len(patterns.get('hammers', [])),
        'elliott_count': len(patterns.get('elliott_impulses', [])),
        'smart_money_count': len(patterns.get('smart_money', [])),
        'composite_score': composite_score
    }
    
    # Outcome: 1 if positive return, 0 if negative
    outcome = 1 if actual_return > 0 else 0
    
    return {
        'features': features,
        'outcome': outcome,
        'return_pct': actual_return,
        'holding_period_days': holding_period_days
    }


