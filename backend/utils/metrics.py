"""
Evaluation Metrics for Model Assessment
Implements MSE and NDCG metrics
"""

import numpy as np
from typing import List, Tuple
from sklearn.metrics import mean_squared_error, mean_absolute_error


class EvaluationMetrics:
    """
    Calculate evaluation metrics for ranking and regression models
    """
    
    @staticmethod
    def mean_squared_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """
        Calculate Mean Squared Error
        
        Args:
            y_true: True values
            y_pred: Predicted values
            
        Returns:
            MSE value
        """
        return mean_squared_error(y_true, y_pred)
    
    @staticmethod
    def root_mean_squared_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculate RMSE"""
        mse = mean_squared_error(y_true, y_pred)
        return np.sqrt(mse)
    
    @staticmethod
    def mean_absolute_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculate MAE"""
        return mean_absolute_error(y_true, y_pred)
    
    @staticmethod
    def dcg_at_k(relevances: List[float], k: int = 10) -> float:
        """
        Calculate Discounted Cumulative Gain at k
        
        DCG@k = rel_1 + rel_2/log2(2) + rel_3/log2(3) + ... + rel_k/log2(k)
        
        Args:
            relevances: List of relevance scores (sorted by ranking)
            k: Truncation point
            
        Returns:
            DCG@k value
        """
        relevances = np.asarray(relevances)[:k]
        gains = relevances / np.log2(np.arange(2, len(relevances) + 2))
        return np.sum(gains)
    
    @staticmethod
    def idcg_at_k(relevances: List[float], k: int = 10) -> float:
        """
        Calculate Ideal Discounted Cumulative Gain at k
        (DCG of perfectly ranked list)
        
        Args:
            relevances: List of relevance scores
            k: Truncation point
            
        Returns:
            IDCG@k value
        """
        sorted_relevances = sorted(relevances, reverse=True)
        return EvaluationMetrics.dcg_at_k(sorted_relevances, k)
    
    @staticmethod
    def ndcg_at_k(y_true: np.ndarray, y_pred: np.ndarray, k: int = 10) -> float:
        """
        Calculate Normalized Discounted Cumulative Gain at k
        
        NDCG@k = DCG@k / IDCG@k
        
        Measures ranking quality: how well predicted ranking matches ideal ranking
        Values range from 0 to 1, higher is better.
        
        Args:
            y_true: True relevance scores
            y_pred: Predicted scores used for ranking
            k: Truncation point
            
        Returns:
            NDCG@k value (between 0 and 1)
        """
        # Sort by predicted scores (descending)
        pred_indices = np.argsort(-y_pred)
        pred_sorted = y_true[pred_indices]
        
        # Calculate DCG
        dcg = EvaluationMetrics.dcg_at_k(pred_sorted, k)
        
        # Calculate IDCG (ideal ranking)
        idcg = EvaluationMetrics.idcg_at_k(y_true, k)
        
        if idcg == 0:
            return 0.0
        
        return dcg / idcg
    
    @staticmethod
    def average_precision_at_k(y_true: np.ndarray, y_pred: np.ndarray, 
                              k: int = 10, threshold: float = 0.5) -> float:
        """
        Calculate Average Precision at k
        
        Args:
            y_true: True binary relevance (1 if relevant, 0 if not)
            y_pred: Predicted scores
            k: Truncation point
            threshold: Score threshold for considering prediction as positive
            
        Returns:
            AP@k value
        """
        pred_indices = np.argsort(-y_pred)[:k]
        predicted_relevant = (y_pred[pred_indices] >= threshold).astype(int)
        true_relevant = y_true[pred_indices]
        
        tp = np.cumsum(predicted_relevant * true_relevant)
        num_predictions = np.arange(1, len(pred_indices) + 1)
        
        precisions = tp / num_predictions
        relevant_predictions = predicted_relevant * true_relevant
        
        if np.sum(relevant_predictions) == 0:
            return 0.0
        
        return np.sum(precisions * relevant_predictions) / np.sum(true_relevant)
    
    @staticmethod
    def mean_reciprocal_rank(y_true: np.ndarray, y_pred: np.ndarray, 
                            threshold: float = 0.5) -> float:
        """
        Calculate Mean Reciprocal Rank
        
        Args:
            y_true: True binary relevance
            y_pred: Predicted scores
            threshold: Score threshold
            
        Returns:
            MRR value
        """
        pred_indices = np.argsort(-y_pred)
        predicted_relevant = (y_pred[pred_indices] >= threshold).astype(int)
        
        for rank, is_relevant in enumerate(predicted_relevant, 1):
            if is_relevant and y_true[pred_indices[rank-1]] > 0:
                return 1.0 / rank
        
        return 0.0
    
    @staticmethod
    def kendall_tau_correlation(y_true_ranks: List[int], y_pred_ranks: List[int]) -> float:
        """
        Calculate Kendall Tau correlation between true and predicted rankings
        
        Args:
            y_true_ranks: True ranking order (0-based indices)
            y_pred_ranks: Predicted ranking order (0-based indices)
            
        Returns:
            Correlation value between -1 and 1
        """
        from scipy.stats import kendalltau
        correlation, _ = kendalltau(y_true_ranks, y_pred_ranks)
        return correlation
    
    @staticmethod
    def spearman_correlation(y_true_scores: np.ndarray, y_pred_scores: np.ndarray) -> float:
        """
        Calculate Spearman rank correlation
        
        Args:
            y_true_scores: True scores
            y_pred_scores: Predicted scores
            
        Returns:
            Correlation value between -1 and 1
        """
        from scipy.stats import spearmanr
        correlation, _ = spearmanr(y_true_scores, y_pred_scores)
        return 0.0 if np.isnan(correlation) else correlation


class ModelEvaluator:
    """
    Comprehensive model evaluation
    """
    
    @staticmethod
    def evaluate_ranking_model(y_true: np.ndarray, y_pred: np.ndarray, 
                              k_values: List[int] = [5, 10, 20]) -> dict:
        """
        Comprehensive evaluation of ranking models
        
        Args:
            y_true: True relevance scores
            y_pred: Predicted scores
            k_values: List of k values for NDCG@k calculation
            
        Returns:
            Dictionary with all metrics
        """
        metrics = {
            'mse': EvaluationMetrics.mean_squared_error(y_true, y_pred),
            'rmse': EvaluationMetrics.root_mean_squared_error(y_true, y_pred),
            'mae': EvaluationMetrics.mean_absolute_error(y_true, y_pred),
            'spearman': EvaluationMetrics.spearman_correlation(y_true, y_pred),
        }
        
        # Add NDCG@k for various k values
        for k in k_values:
            if k <= len(y_true):
                ndcg = EvaluationMetrics.ndcg_at_k(y_true, y_pred, k=k)
                metrics[f'ndcg_at_{k}'] = ndcg
        
        return metrics
    
    @staticmethod
    def compare_models(models_predictions: dict, y_true: np.ndarray) -> dict:
        """
        Compare multiple models
        
        Args:
            models_predictions: {model_name: predictions_array}
            y_true: True scores
            
        Returns:
            Dictionary with comparison metrics for each model
        """
        comparison = {}
        for model_name, y_pred in models_predictions.items():
            comparison[model_name] = ModelEvaluator.evaluate_ranking_model(y_true, y_pred)
        
        return comparison
