"""
Configuration manager for Crop DCGAN project.
Loads YAML configs and provides centralized access to all hyperparameters.
"""

import os
import yaml
from typing import Any, Dict
from dataclasses import dataclass, asdict


@dataclass
class DataConfig:
    """Data pipeline configuration."""
    dataset_path: str
    image_size: int
    channels: int
    classes: list
    train_split: float
    val_split: float
    test_split: float
    batch_size: int
    num_workers: int
    normalize_range: list  # [-1, 1] for tanh output
    augmentation: bool


@dataclass
class GANConfig:
    """DCGAN architecture configuration."""
    latent_dim: int
    generator_channels: int
    discriminator_channels: int
    kernel_size: int
    batch_norm: bool
    dropout_rate: float
    use_spectral_norm: bool


@dataclass
class TrainingConfig:
    """Training loop configuration."""
    learning_rate_g: float
    learning_rate_d: float
    beta1: float
    beta2: float
    num_epochs: int
    label_smoothing: bool
    smooth_real_labels: float
    label_flip_probability: float
    input_noise_std: float
    gradient_clip: float
    save_interval: int
    log_interval: int
    device: str
    mixed_precision: bool


@dataclass
class EvalConfig:
    """Evaluation configuration."""
    inception_model: str
    fid_batch_size: int
    num_samples_eval: int
    save_samples: bool
    compute_fid: bool
    compute_is: bool


class Config:
    """Main configuration class that loads and manages all configs."""
    
    def __init__(self, config_dir: str = "configs"):
        self.config_dir = config_dir
        self.data_config = None
        self.gan_config = None
        self.train_config = None
        self.eval_config = None
        
        self._load_configs()
    
    def _load_configs(self):
        """Load all YAML configuration files."""
        self.data_config = self._load_yaml_config(
            "data_config.yaml", DataConfig
        )
        self.gan_config = self._load_yaml_config(
            "gan_config.yaml", GANConfig
        )
        self.train_config = self._load_yaml_config(
            "train_config.yaml", TrainingConfig
        )
        self.eval_config = self._load_yaml_config(
            "eval_config.yaml", EvalConfig
        )
    
    def _load_yaml_config(self, filename: str, dataclass_type) -> Any:
        """Load a single YAML config file and return as dataclass instance."""
        filepath = os.path.join(self.config_dir, filename)
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Config file not found: {filepath}")
        
        with open(filepath, 'r') as f:
            data = yaml.safe_load(f)
        
        return dataclass_type(**data)
    
    def to_dict(self) -> Dict[str, Dict[str, Any]]:
        """Convert all configs to dictionary format."""
        return {
            'data': asdict(self.data_config),
            'gan': asdict(self.gan_config),
            'train': asdict(self.train_config),
            'eval': asdict(self.eval_config)
        }
    
    def save_configs(self, output_dir: str):
        """Save all current configs to YAML files."""
        os.makedirs(output_dir, exist_ok=True)
        
        configs = {
            'data_config.yaml': asdict(self.data_config),
            'gan_config.yaml': asdict(self.gan_config),
            'train_config.yaml': asdict(self.train_config),
            'eval_config.yaml': asdict(self.eval_config)
        }
        
        for filename, config_dict in configs.items():
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w') as f:
                yaml.dump(config_dict, f, default_flow_style=False, sort_keys=False)
    
    def __repr__(self) -> str:
        """String representation of all configs."""
        config_dict = self.to_dict()
        return "\n".join(
            f"{section.upper()}:\n" + 
            "\n".join(f"  {k}: {v}" for k, v in section_dict.items())
            for section, section_dict in config_dict.items()
        )
