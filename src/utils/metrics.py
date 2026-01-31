"""
Metrics calculation utilities for DCGAN evaluation.
Includes Inception Score (IS) and Fréchet Inception Distance (FID).
"""

import numpy as np
from typing import Tuple, List
import tensorflow as tf
from sklearn.metrics import f1_score, precision_recall_fscore_support, confusion_matrix
import os


class MetricsTracker:
    """Track training metrics across epochs."""
    
    def __init__(self):
        """Initialize metrics tracker."""
        self.g_losses = []
        self.d_losses = []
        self.d_real_acc = []
        self.d_fake_acc = []
        self.inception_scores = []
        self.fid_scores = []
    
    def update_losses(self, g_loss: float, d_loss: float):
        """Update generator and discriminator losses."""
        self.g_losses.append(float(g_loss))
        self.d_losses.append(float(d_loss))
    
    def update_accuracies(self, real_acc: float, fake_acc: float):
        """Update discriminator accuracies."""
        self.d_real_acc.append(float(real_acc))
        self.d_fake_acc.append(float(fake_acc))
    
    def update_is_score(self, is_score: float):
        """Update Inception Score."""
        self.inception_scores.append(float(is_score))
    
    def update_fid_score(self, fid_score: float):
        """Update FID Score."""
        self.fid_scores.append(float(fid_score))
    
    def get_summary(self) -> dict:
        """Get summary of all tracked metrics."""
        return {
            'g_loss_mean': float(np.mean(self.g_losses)) if self.g_losses else 0,
            'g_loss_std': float(np.std(self.g_losses)) if self.g_losses else 0,
            'd_loss_mean': float(np.mean(self.d_losses)) if self.d_losses else 0,
            'd_loss_std': float(np.std(self.d_losses)) if self.d_losses else 0,
            'd_real_acc_mean': float(np.mean(self.d_real_acc)) if self.d_real_acc else 0,
            'd_fake_acc_mean': float(np.mean(self.d_fake_acc)) if self.d_fake_acc else 0,
            'is_mean': float(np.mean(self.inception_scores)) if self.inception_scores else 0,
            'fid_mean': float(np.mean(self.fid_scores)) if self.fid_scores else 0
        }
    
    def save_to_csv(self, filepath: str):
        """Save metrics to CSV file."""
        import csv
        
        os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)
        
        max_len = max(
            len(self.g_losses),
            len(self.d_losses),
            len(self.d_real_acc),
            len(self.d_fake_acc),
            len(self.inception_scores),
            len(self.fid_scores)
        )
        
        # Pad lists with None
        g_losses = self.g_losses + [None] * (max_len - len(self.g_losses))
        d_losses = self.d_losses + [None] * (max_len - len(self.d_losses))
        d_real_acc = self.d_real_acc + [None] * (max_len - len(self.d_real_acc))
        d_fake_acc = self.d_fake_acc + [None] * (max_len - len(self.d_fake_acc))
        is_scores = self.inception_scores + [None] * (max_len - len(self.inception_scores))
        fid_scores = self.fid_scores + [None] * (max_len - len(self.fid_scores))
        
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['epoch', 'g_loss', 'd_loss', 'd_real_acc', 'd_fake_acc', 'is_score', 'fid_score'])
            for i in range(max_len):
                writer.writerow([i, g_losses[i], d_losses[i], d_real_acc[i], d_fake_acc[i], is_scores[i], fid_scores[i]])


def calculate_inception_score(predictions: np.ndarray, num_splits: int = 10) -> Tuple[float, float]:
    """
    Calculate Inception Score.
    
    Args:
        predictions: Array of shape (N, num_classes) with class probabilities
        num_splits: Number of splits for computing variance
    
    Returns:
        Tuple of (mean_is, std_is)
    """
    scores = []
    N = predictions.shape[0]
    split_size = N // num_splits
    
    for i in range(num_splits):
        part = predictions[i * split_size:(i + 1) * split_size]
        p_y = np.mean(part, axis=0)
        
        # KL divergence
        kl_div = np.sum(part * (np.log(part + 1e-10) - np.log(p_y + 1e-10)), axis=1)
        score = np.exp(np.mean(kl_div))
        scores.append(score)
    
    return float(np.mean(scores)), float(np.std(scores))


def calculate_fid(real_features: np.ndarray, fake_features: np.ndarray) -> float:
    """
    Calculate Fréchet Inception Distance (FID).
    
    Args:
        real_features: Array of shape (N, feature_dim) - real image features
        fake_features: Array of shape (N, feature_dim) - fake image features
    
    Returns:
        FID score (lower is better)
    """
    real_mean = np.mean(real_features, axis=0)
    fake_mean = np.mean(fake_features, axis=0)
    
    real_cov = np.cov(real_features.T)
    fake_cov = np.cov(fake_features.T)
    
    # Compute FID
    diff = real_mean - fake_mean
    
    # Matrix square root
    try:
        covmean = _matrix_sqrt(real_cov @ fake_cov)
    except:
        covmean = np.zeros_like(real_cov)
    
    fid = float(np.sum(diff ** 2) + np.trace(real_cov) + np.trace(fake_cov) - 2 * np.trace(covmean))
    
    return max(0.0, fid)


def _matrix_sqrt(A: np.ndarray) -> np.ndarray:
    """Compute matrix square root."""
    eigenvalues, eigenvectors = np.linalg.eigh(A)
    eigenvalues[eigenvalues < 0] = 0
    return eigenvectors @ np.diag(np.sqrt(eigenvalues)) @ eigenvectors.T


def compute_classifier_metrics(y_true: np.ndarray, y_pred: np.ndarray, class_names: List[str]) -> dict:
    """
    Compute classification metrics.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        class_names: List of class names
    
    Returns:
        Dictionary with metrics
    """
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, average=None
    )
    
    cm = confusion_matrix(y_true, y_pred)
    
    f1_macro = f1_score(y_true, y_pred, average='macro')
    f1_weighted = f1_score(y_true, y_pred, average='weighted')
    
    return {
        'precision_per_class': {name: float(p) for name, p in zip(class_names, precision)},
        'recall_per_class': {name: float(r) for name, r in zip(class_names, recall)},
        'f1_per_class': {name: float(f) for name, f in zip(class_names, f1)},
        'support_per_class': {name: int(s) for name, s in zip(class_names, support)},
        'f1_macro': float(f1_macro),
        'f1_weighted': float(f1_weighted),
        'confusion_matrix': cm.tolist()
    }
