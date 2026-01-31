"""
Classifier evaluation comparing performance with and without synthetic data.
"""

import os
import numpy as np
import json
import tensorflow as tf
from pathlib import Path
import matplotlib.pyplot as plt

from classifier_train import ClassifierTrainer, DiseaseClassifier
from utils.metrics import compute_classifier_metrics


class ClassifierEvaluator:
    """Evaluate classifier performance with/without synthetic augmentation."""
    
    def __init__(self, num_classes: int, class_names: list, output_dir: str = "eval_outputs"):
        """
        Initialize evaluator.
        
        Args:
            num_classes: Number of disease classes
            class_names: Names of classes
            output_dir: Output directory
        """
        self.num_classes = num_classes
        self.class_names = class_names
        self.output_dir = output_dir
        
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'metrics'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'plots'), exist_ok=True)
        
        self.results = {}
    
    def evaluate_models(
        self,
        classifier_real,
        classifier_augmented,
        test_dataset,
        test_labels
    ) -> dict:
        """
        Evaluate both classifiers.
        
        Args:
            classifier_real: Classifier trained on real images only
            classifier_augmented: Classifier trained on real + synthetic images
            test_dataset: Test dataset
            test_labels: True test labels
        
        Returns:
            Dictionary with evaluation metrics
        """
        results = {
            'real_only': {},
            'with_augmentation': {}
        }
        
        # Evaluate real-only classifier
        print("\nEvaluating Real-Only Classifier...")
        preds_real, probs_real = classifier_real.predict(test_dataset)
        
        metrics_real = compute_classifier_metrics(test_labels, preds_real, self.class_names)
        results['real_only'] = metrics_real
        
        print(f"Accuracy: {sum(preds_real == test_labels) / len(test_labels):.4f}")
        print(f"F1 (Macro): {metrics_real['f1_macro']:.4f}")
        
        # Evaluate augmented classifier
        print("\nEvaluating Augmented Classifier...")
        preds_aug, probs_aug = classifier_augmented.predict(test_dataset)
        
        metrics_aug = compute_classifier_metrics(test_labels, preds_aug, self.class_names)
        results['with_augmentation'] = metrics_aug
        
        print(f"Accuracy: {sum(preds_aug == test_labels) / len(test_labels):.4f}")
        print(f"F1 (Macro): {metrics_aug['f1_macro']:.4f}")
        
        # Compute improvements
        accuracy_improvement = (
            (sum(preds_aug == test_labels) - sum(preds_real == test_labels)) / len(test_labels) * 100
        )
        f1_improvement = (metrics_aug['f1_macro'] - metrics_real['f1_macro']) * 100
        
        results['improvements'] = {
            'accuracy_improvement': float(accuracy_improvement),
            'f1_improvement': float(f1_improvement)
        }
        
        self.results = results
        return results
    
    def plot_comparison(self, output_name: str = "classifier_comparison"):
        """
        Plot performance comparison.
        
        Args:
            output_name: Name for output file
        """
        metrics_real = self.results['real_only']
        metrics_aug = self.results['with_augmentation']
        
        fig, axes = plt.subplots(1, 3, figsize=(16, 5))
        
        # Precision comparison
        precisions_real = [metrics_real['precision_per_class'][cls] for cls in self.class_names]
        precisions_aug = [metrics_aug['precision_per_class'][cls] for cls in self.class_names]
        
        x = np.arange(len(self.class_names))
        width = 0.35
        
        axes[0].bar(x - width/2, precisions_real, width, label='Real Only', alpha=0.8)
        axes[0].bar(x + width/2, precisions_aug, width, label='With Synthetic', alpha=0.8)
        axes[0].set_xlabel('Disease Class')
        axes[0].set_ylabel('Precision')
        axes[0].set_title('Precision per Class')
        axes[0].set_xticks(x)
        axes[0].set_xticklabels(self.class_names, rotation=45)
        axes[0].legend()
        axes[0].grid(axis='y', alpha=0.3)
        
        # Recall comparison
        recalls_real = [metrics_real['recall_per_class'][cls] for cls in self.class_names]
        recalls_aug = [metrics_aug['recall_per_class'][cls] for cls in self.class_names]
        
        axes[1].bar(x - width/2, recalls_real, width, label='Real Only', alpha=0.8)
        axes[1].bar(x + width/2, recalls_aug, width, label='With Synthetic', alpha=0.8)
        axes[1].set_xlabel('Disease Class')
        axes[1].set_ylabel('Recall')
        axes[1].set_title('Recall per Class')
        axes[1].set_xticks(x)
        axes[1].set_xticklabels(self.class_names, rotation=45)
        axes[1].legend()
        axes[1].grid(axis='y', alpha=0.3)
        
        # F1 comparison
        f1s_real = [metrics_real['f1_per_class'][cls] for cls in self.class_names]
        f1s_aug = [metrics_aug['f1_per_class'][cls] for cls in self.class_names]
        
        axes[2].bar(x - width/2, f1s_real, width, label='Real Only', alpha=0.8)
        axes[2].bar(x + width/2, f1s_aug, width, label='With Synthetic', alpha=0.8)
        axes[2].set_xlabel('Disease Class')
        axes[2].set_ylabel('F1 Score')
        axes[2].set_title('F1 Score per Class')
        axes[2].set_xticks(x)
        axes[2].set_xticklabels(self.class_names, rotation=45)
        axes[2].legend()
        axes[2].grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plot_path = os.path.join(self.output_dir, 'plots', f'{output_name}.png')
        plt.savefig(plot_path, dpi=100, bbox_inches='tight')
        plt.close()
        
        print(f"Comparison plot saved to {plot_path}")
    
    def save_results(self, output_file: str = "evaluation_results.json"):
        """
        Save evaluation results to JSON.
        
        Args:
            output_file: Output filename
        """
        output_path = os.path.join(self.output_dir, 'metrics', output_file)
        
        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        print(f"Results saved to {output_path}")
    
    def print_summary(self):
        """Print evaluation summary."""
        print("\n" + "="*70)
        print("CLASSIFIER EVALUATION SUMMARY")
        print("="*70)
        
        print("\nREAL-ONLY CLASSIFIER:")
        self._print_metrics(self.results['real_only'])
        
        print("\nWITH SYNTHETIC AUGMENTATION:")
        self._print_metrics(self.results['with_augmentation'])
        
        print("\nIMPROVEMENT:")
        improvements = self.results['improvements']
        print(f"Accuracy Improvement: {improvements['accuracy_improvement']:+.2f}%")
        print(f"F1 (Macro) Improvement: {improvements['f1_improvement']:+.2f}%")
        
        print("\n" + "="*70)
    
    def _print_metrics(self, metrics: dict):
        """Print metrics for a classifier."""
        print(f"F1 (Macro): {metrics['f1_macro']:.4f}")
        print(f"F1 (Weighted): {metrics['f1_weighted']:.4f}")
        
        print("\nPer-Class Metrics:")
        for cls in self.class_names:
            print(f"  {cls}:")
            print(f"    Precision: {metrics['precision_per_class'][cls]:.4f}")
            print(f"    Recall:    {metrics['recall_per_class'][cls]:.4f}")
            print(f"    F1:        {metrics['f1_per_class'][cls]:.4f}")
            print(f"    Support:   {metrics['support_per_class'][cls]}")
