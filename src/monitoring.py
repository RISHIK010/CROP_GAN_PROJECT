"""
Monitoring and model versioning utilities.
Tracks model performance, API usage, and system health.
"""

import os
import json
import yaml
from datetime import datetime
from typing import Dict, Any, List
from pathlib import Path
import numpy as np


class ModelRegistry:
    """Registry for managing model versions and metadata."""
    
    def __init__(self, registry_dir: str = "model_registry"):
        """
        Initialize model registry.
        
        Args:
            registry_dir: Directory to store model metadata
        """
        self.registry_dir = registry_dir
        os.makedirs(registry_dir, exist_ok=True)
        self.registry_file = os.path.join(registry_dir, "models.json")
        
        # Load existing registry or create new
        if os.path.exists(self.registry_file):
            with open(self.registry_file, 'r') as f:
                self.models = json.load(f)
        else:
            self.models = {}
    
    def register_model(
        self,
        model_name: str,
        model_path: str,
        version: str,
        crop_type: str,
        disease_type: str,
        metrics: Dict[str, Any],
        hyperparameters: Dict[str, Any],
        training_data_info: Dict[str, Any]
    ):
        """
        Register a new model version.
        
        Args:
            model_name: Name of the model
            model_path: Path to saved model
            version: Version string (e.g., "1.0.0")
            crop_type: Crop type this model was trained on
            disease_type: Disease type this model was trained on
            metrics: Performance metrics (IS, FID, etc.)
            hyperparameters: Training hyperparameters
            training_data_info: Information about training data
        """
        model_id = f"{model_name}_{version}"
        
        self.models[model_id] = {
            'id': model_id,
            'name': model_name,
            'version': version,
            'path': model_path,
            'crop_type': crop_type,
            'disease_type': disease_type,
            'metrics': metrics,
            'hyperparameters': hyperparameters,
            'training_data_info': training_data_info,
            'registered_at': datetime.now().isoformat(),
            'status': 'active'
        }
        
        self._save_registry()
        print(f"Registered model: {model_id}")
    
    def get_model(self, model_id: str) -> Dict[str, Any]:
        """Get model metadata by ID."""
        return self.models.get(model_id, None)
    
    def list_models(self, status: str = None) -> List[Dict[str, Any]]:
        """List all models or filter by status."""
        models = list(self.models.values())
        
        if status:
            models = [m for m in models if m['status'] == status]
        
        return models
    
    def update_model_status(self, model_id: str, status: str):
        """Update model status."""
        if model_id in self.models:
            self.models[model_id]['status'] = status
            self._save_registry()
            print(f"Updated {model_id} status to {status}")
    
    def _save_registry(self):
        """Save registry to JSON file."""
        with open(self.registry_file, 'w') as f:
            json.dump(self.models, f, indent=2)
    
    def export_registry(self, output_file: str):
        """Export registry as YAML."""
        with open(output_file, 'w') as f:
            yaml.dump(self.models, f, default_flow_style=False)
        print(f"Registry exported to {output_file}")


class APIUsageMonitor:
    """Monitor API usage and performance."""
    
    def __init__(self, log_dir: str = "api_logs"):
        """
        Initialize API monitor.
        
        Args:
            log_dir: Directory to store logs
        """
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        
        self.usage_log = os.path.join(log_dir, "usage.jsonl")
        self.stats_file = os.path.join(log_dir, "stats.json")
    
    def log_request(
        self,
        endpoint: str,
        method: str,
        crop_type: str,
        disease_type: str,
        num_images: int,
        response_time: float,
        status_code: int
    ):
        """Log API request."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'endpoint': endpoint,
            'method': method,
            'crop_type': crop_type,
            'disease_type': disease_type,
            'num_images': num_images,
            'response_time': response_time,
            'status_code': status_code
        }
        
        # Append to JSONL file
        with open(self.usage_log, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def compute_statistics(self) -> Dict[str, Any]:
        """Compute usage statistics."""
        if not os.path.exists(self.usage_log):
            return {}
        
        # Read all log entries
        entries = []
        with open(self.usage_log, 'r') as f:
            for line in f:
                try:
                    entries.append(json.loads(line))
                except:
                    pass
        
        if not entries:
            return {}
        
        # Compute statistics
        stats = {
            'total_requests': len(entries),
            'timestamp': datetime.now().isoformat(),
            'average_response_time': float(np.mean([e['response_time'] for e in entries])),
            'max_response_time': float(np.max([e['response_time'] for e in entries])),
            'min_response_time': float(np.min([e['response_time'] for e in entries])),
            'total_images_generated': sum(e['num_images'] for e in entries),
            'success_rate': float(
                len([e for e in entries if e['status_code'] == 200]) / len(entries) * 100
            ),
            'most_requested_crop': self._get_most_frequent(entries, 'crop_type'),
            'most_requested_disease': self._get_most_frequent(entries, 'disease_type')
        }
        
        return stats
    
    def _get_most_frequent(self, entries: List[Dict], key: str) -> str:
        """Get most frequently requested item."""
        counts = {}
        for entry in entries:
            item = entry.get(key, 'unknown')
            counts[item] = counts.get(item, 0) + 1
        
        if not counts:
            return 'unknown'
        
        return max(counts, key=counts.get)
    
    def save_statistics(self):
        """Save statistics to file."""
        stats = self.compute_statistics()
        
        with open(self.stats_file, 'w') as f:
            json.dump(stats, f, indent=2)
        
        print(f"Statistics saved to {self.stats_file}")
    
    def print_statistics(self):
        """Print usage statistics."""
        stats = self.compute_statistics()
        
        if not stats:
            print("No usage data available")
            return
        
        print("\n" + "="*60)
        print("API USAGE STATISTICS")
        print("="*60)
        print(f"Total Requests: {stats.get('total_requests', 0)}")
        print(f"Total Images Generated: {stats.get('total_images_generated', 0)}")
        print(f"Average Response Time: {stats.get('average_response_time', 0):.2f}s")
        print(f"Success Rate: {stats.get('success_rate', 0):.1f}%")
        print(f"Most Requested Crop: {stats.get('most_requested_crop', 'N/A')}")
        print(f"Most Requested Disease: {stats.get('most_requested_disease', 'N/A')}")
        print("="*60 + "\n")


class PerformanceMonitor:
    """Monitor model performance metrics over time."""
    
    def __init__(self, monitoring_dir: str = "monitoring"):
        """
        Initialize performance monitor.
        
        Args:
            monitoring_dir: Directory to store monitoring data
        """
        self.monitoring_dir = monitoring_dir
        os.makedirs(monitoring_dir, exist_ok=True)
        self.metrics_file = os.path.join(monitoring_dir, "metrics.jsonl")
    
    def log_metrics(
        self,
        model_id: str,
        is_score: float,
        fid_score: float,
        classifier_accuracy: float = None,
        classifier_f1: float = None
    ):
        """Log performance metrics."""
        metric_entry = {
            'timestamp': datetime.now().isoformat(),
            'model_id': model_id,
            'is_score': float(is_score),
            'fid_score': float(fid_score),
            'classifier_accuracy': float(classifier_accuracy) if classifier_accuracy else None,
            'classifier_f1': float(classifier_f1) if classifier_f1 else None
        }
        
        with open(self.metrics_file, 'a') as f:
            f.write(json.dumps(metric_entry) + '\n')
    
    def get_metrics_trend(self, model_id: str = None) -> List[Dict]:
        """Get metrics trend over time."""
        if not os.path.exists(self.metrics_file):
            return []
        
        entries = []
        with open(self.metrics_file, 'r') as f:
            for line in f:
                try:
                    entry = json.loads(line)
                    if model_id is None or entry['model_id'] == model_id:
                        entries.append(entry)
                except:
                    pass
        
        return entries
    
    def detect_performance_drift(self, model_id: str, threshold: float = 0.1) -> bool:
        """
        Detect if model performance has drifted.
        
        Args:
            model_id: Model ID to check
            threshold: Performance degradation threshold
        
        Returns:
            True if drift detected, False otherwise
        """
        entries = self.get_metrics_trend(model_id)
        
        if len(entries) < 2:
            return False
        
        # Compare latest with earlier performance
        latest = entries[-1]
        earlier = entries[0]
        
        # Check FID (lower is better)
        fid_degradation = (latest['fid_score'] - earlier['fid_score']) / earlier['fid_score']
        
        return fid_degradation > threshold


def create_monitoring_config(output_file: str = "monitoring_config.yaml"):
    """Create default monitoring configuration."""
    config = {
        'monitoring': {
            'enabled': True,
            'api_logging': True,
            'performance_tracking': True,
            'drift_detection': {
                'enabled': True,
                'threshold': 0.1,
                'check_interval_days': 7
            },
            'log_retention_days': 90
        },
        'alerts': {
            'enabled': True,
            'high_latency_threshold_ms': 5000,
            'low_success_rate_threshold': 0.95
        }
    }
    
    with open(output_file, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)
    
    print(f"Monitoring config created: {output_file}")
