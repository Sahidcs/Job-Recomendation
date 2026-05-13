"""
Multiple Scoring Models for Job Recommendations
Implements:
1. Constrained Optimization using SLSQP
2. Probabilistic Model using Logistic Regression
3. Non-linear Learning-to-Rank using Random Forest
4. Rank Aggregation using Borda Count
"""

import numpy as np
from scipy.optimize import minimize
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import pickle
from typing import List, Dict, Tuple
import os


class SLSQPOptimizationModel:
    """
    Constrained Optimization Model using SLSQP (Sequential Least Squares Programming)
    Optimizes weights for different features to maximize job-candidate compatibility
    """
    
    def __init__(self):
        self.weights = None
        self.scaler = StandardScaler()
        self.feature_names = ['skills_match', 'cgpa_score', 'experience_years', 
                             'domain_match', 'location_preference']
    
    def objective_function(self, weights, X, y):
        """Objective function to minimize (negative correlation)"""
        predictions = np.dot(X, weights)
        correlation = np.corrcoef(predictions, y)[0, 1]
        if np.isnan(correlation):
            return 1.0
        return -correlation
    
    def fit(self, X: np.ndarray, y: np.ndarray):
        """
        Fit the model using SLSQP optimization
        X: Features array (n_samples, n_features)
        y: Target compatibility scores (n_samples,)
        """
        # Normalize features
        X_scaled = self.scaler.fit_transform(X)
        
        # Initial weights
        x0 = np.ones(X_scaled.shape[1]) / X_scaled.shape[1]
        
        # Constraints: weights sum to 1
        constraints = {'type': 'eq', 'fun': lambda x: np.sum(x) - 1}
        
        # Bounds: weights between 0 and 1
        bounds = [(0, 1) for _ in range(len(x0))]
        
        # Optimize
        result = minimize(
            self.objective_function,
            x0,
            args=(X_scaled, y),
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        
        self.weights = result.x
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict compatibility scores"""
        if self.weights is None:
            raise ValueError("Model must be fitted before prediction")
        X_scaled = self.scaler.transform(X)
        return np.dot(X_scaled, self.weights)


class LogisticRegressionModel:
    """
    Probabilistic Model using Logistic Regression
    Predicts compatibility probability between candidate and job
    """
    
    def __init__(self):
        self.model = LogisticRegression(random_state=42, max_iter=1000)
        self.scaler = StandardScaler()
        self.feature_names = ['skills_match', 'cgpa_score', 'experience_years', 
                             'domain_match', 'location_preference']
    
    def fit(self, X: np.ndarray, y: np.ndarray):
        """
        Fit logistic regression model
        X: Features array
        y: Binary labels (suitable=1, not suitable=0)
        """
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        return self
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Return probability estimates"""
        X_scaled = self.scaler.transform(X)
        return self.model.predict_proba(X_scaled)[:, 1]
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Return binary predictions"""
        X_scaled = self.scaler.transform(X)
        return self.model.predict(X_scaled)


class RandomForestRankingModel:
    """
    Non-linear Learning-to-Rank Model using Random Forest
    Learns complex non-linear relationships between features and job suitability
    """
    
    def __init__(self, n_estimators=100, random_state=42):
        self.model = RandomForestRegressor(
            n_estimators=n_estimators,
            random_state=random_state,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2
        )
        self.scaler = StandardScaler()
        self.feature_names = ['skills_match', 'cgpa_score', 'experience_years', 
                             'domain_match', 'location_preference']
        self.feature_importance = None
    
    def fit(self, X: np.ndarray, y: np.ndarray):
        """
        Fit random forest ranking model
        X: Features array
        y: Suitability scores (continuous 0-1 range)
        """
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        self.feature_importance = self.model.feature_importances_
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict suitability scores"""
        X_scaled = self.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        # Clip predictions to [0, 1] range
        return np.clip(predictions, 0, 1)
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance scores"""
        if self.feature_importance is None:
            return {}
        return {
            name: importance 
            for name, importance in zip(self.feature_names, self.feature_importance)
        }


class BordaCountAggregator:
    """
    Rank Aggregation using Borda Count Method
    Combines rankings from multiple models into a single stable ranking
    """
    
    def __init__(self):
        self.model_weights = {'slsqp': 0.3, 'logistic': 0.3, 'random_forest': 0.4}
    
    def set_model_weights(self, weights: Dict[str, float]):
        """Set custom weights for models"""
        if abs(sum(weights.values()) - 1.0) > 0.01:
            raise ValueError("Weights must sum to approximately 1.0")
        self.model_weights = weights
    
    def aggregate_rankings(self, 
                          slsqp_scores: np.ndarray,
                          logistic_scores: np.ndarray,
                          rf_scores: np.ndarray) -> np.ndarray:
        """
        Aggregate scores from multiple models using weighted Borda Count
        
        Args:
            slsqp_scores: Scores from SLSQP model
            logistic_scores: Probability scores from Logistic Regression
            rf_scores: Scores from Random Forest model
            
        Returns:
            Aggregated final scores
        """
        slsqp_normalized = self._borda_points(slsqp_scores)
        logistic_normalized = self._borda_points(logistic_scores)
        rf_normalized = self._borda_points(rf_scores)

        final_scores = (
            self.model_weights['slsqp'] * slsqp_normalized +
            self.model_weights['logistic'] * logistic_normalized +
            self.model_weights['random_forest'] * rf_normalized
        )
        
        return final_scores

    @staticmethod
    def _borda_points(scores: np.ndarray) -> np.ndarray:
        """Convert model scores into normalized Borda points."""
        n_items = len(scores)
        if n_items == 0:
            return np.array([])
        if n_items == 1:
            return np.array([1.0])

        ranked_indices = np.argsort(-scores)
        points = np.zeros(n_items, dtype=float)
        for rank_position, original_index in enumerate(ranked_indices):
            points[original_index] = n_items - rank_position - 1
        return points / (n_items - 1)
    
    @staticmethod
    def _normalize_scores(scores: np.ndarray) -> np.ndarray:
        """Normalize scores to [0, 1] range"""
        min_score = np.min(scores)
        max_score = np.max(scores)
        
        if max_score == min_score:
            return np.ones_like(scores) * 0.5
        
        return (scores - min_score) / (max_score - min_score)
    
    @staticmethod
    def rank_by_scores(scores: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Convert scores to rankings
        
        Returns:
            Tuple of (sorted_indices, sorted_scores)
        """
        sorted_indices = np.argsort(-scores)  # Sort in descending order
        return sorted_indices, scores[sorted_indices]


class EnsembleRecommendationModel:
    """
    Ensemble model combining all three scoring models with Borda Count aggregation
    """
    
    def __init__(self):
        self.slsqp_model = SLSQPOptimizationModel()
        self.logistic_model = LogisticRegressionModel()
        self.rf_model = RandomForestRankingModel()
        self.aggregator = BordaCountAggregator()
        self.is_fitted = False
    
    def fit(self, X: np.ndarray, y_regression: np.ndarray, y_binary: np.ndarray = None):
        """
        Fit all models
        
        Args:
            X: Feature matrix
            y_regression: Continuous suitability scores for SLSQP and RF
            y_binary: Binary labels for Logistic Regression (if None, derived from regression scores)
        """
        if y_binary is None:
            # Convert regression scores to binary labels (threshold at 0.5)
            y_binary = (y_regression > 0.5).astype(int)
        
        self.slsqp_model.fit(X, y_regression)
        self.logistic_model.fit(X, y_binary)
        self.rf_model.fit(X, y_regression)
        
        self.is_fitted = True
        return self
    
    def predict(self, X: np.ndarray) -> Dict:
        """
        Generate final recommendations using ensemble approach
        
        Returns:
            Dictionary with individual scores, final scores, and rankings
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before prediction")
        
        slsqp_scores = self.slsqp_model.predict(X)
        logistic_scores = self.logistic_model.predict_proba(X)
        rf_scores = self.rf_model.predict(X)
        
        # Aggregate scores
        final_scores = self.aggregator.aggregate_rankings(
            slsqp_scores, logistic_scores, rf_scores
        )
        
        # Get rankings
        sorted_indices, sorted_scores = self.aggregator.rank_by_scores(final_scores)
        
        return {
            'final_scores': final_scores,
            'sorted_indices': sorted_indices,
            'sorted_scores': sorted_scores,
            'slsqp_scores': slsqp_scores,
            'logistic_scores': logistic_scores,
            'rf_scores': rf_scores,
            'feature_importance': self.rf_model.get_feature_importance()
        }
    
    def save_model(self, filepath: str):
        """Save the entire ensemble model"""
        import pickle
        with open(filepath, 'wb') as f:
            pickle.dump(self, f)
    
    @staticmethod
    def load_model(filepath: str):
        """Load saved ensemble model"""
        with open(filepath, 'rb') as f:
            return pickle.load(f)
