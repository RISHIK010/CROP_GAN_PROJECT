"""
Inference module for generating synthetic crop leaf disease images.
Provides simple API for loading model and generating images.
"""

import os
import numpy as np
import tensorflow as tf
from pathlib import Path
from typing import Tuple, Optional
import json


class InferenceEngine:
    """Inference engine for DCGAN image generation."""
    
    def __init__(self, model_path: str, latent_dim: int = 100):
        """
        Initialize inference engine.
        
        Args:
            model_path: Path to saved generator model (.keras file)
            latent_dim: Dimension of latent vector
        """
        self.model_path = model_path
        self.latent_dim = latent_dim
        self.generator = None
        
        self._load_model()
    
    def _load_model(self):
        """Load pre-trained generator model."""
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Model not found: {self.model_path}")
        
        self.generator = tf.keras.models.load_model(self.model_path)
        print(f"Loaded generator from {self.model_path}")
    
    def generate_images(
        self,
        num_images: int = 16,
        random_seed: Optional[int] = None
    ) -> np.ndarray:
        """
        Generate synthetic crop leaf disease images.
        
        Args:
            num_images: Number of images to generate
            random_seed: Optional random seed for reproducibility
        
        Returns:
            Array of shape (num_images, 64, 64, 3) in [-1, 1]
        """
        if random_seed is not None:
            np.random.seed(random_seed)
            tf.random.set_seed(random_seed)
        
        # Sample latent vectors
        latent_vectors = np.random.normal(0, 1, (num_images, self.latent_dim))
        latent_vectors = tf.constant(latent_vectors, dtype=tf.float32)
        
        # Generate images (no gradient computation needed)
        generated_images = self.generator(latent_vectors, training=False)
        
        return generated_images.numpy()
    
    def generate_and_denormalize(
        self,
        num_images: int = 16,
        random_seed: Optional[int] = None
    ) -> np.ndarray:
        """
        Generate images and denormalize to [0, 255].
        
        Args:
            num_images: Number of images to generate
            random_seed: Optional random seed
        
        Returns:
            Array of shape (num_images, 64, 64, 3) with values in [0, 255]
        """
        images = self.generate_images(num_images, random_seed)
        
        # Denormalize: [-1, 1] -> [0, 1] -> [0, 255]
        images = ((images + 1) / 2 * 255).astype(np.uint8)
        
        return images
    
    def save_generated_images(
        self,
        output_dir: str,
        num_images: int = 100,
        prefix: str = "generated"
    ):
        """
        Generate and save images to disk.
        
        Args:
            output_dir: Directory to save images
            num_images: Number of images to generate
            prefix: Prefix for filenames
        """
        import cv2
        
        os.makedirs(output_dir, exist_ok=True)
        
        images = self.generate_and_denormalize(num_images)
        
        for idx, img in enumerate(images):
            filename = os.path.join(output_dir, f'{prefix}_{idx:05d}.jpg')
            # Convert from RGB to BGR for cv2
            cv2.imwrite(filename, cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
        
        print(f"Saved {num_images} images to {output_dir}")
    
    def generate_with_interpolation(
        self,
        num_steps: int = 10,
        num_curves: int = 3
    ) -> np.ndarray:
        """
        Generate images with latent space interpolation.
        
        Args:
            num_steps: Number of interpolation steps per curve
            num_curves: Number of interpolation curves
        
        Returns:
            Array of interpolated images
        """
        all_images = []
        
        for _ in range(num_curves):
            # Sample two random latent vectors
            z1 = np.random.normal(0, 1, (1, self.latent_dim))
            z2 = np.random.normal(0, 1, (1, self.latent_dim))
            
            # Interpolate
            alphas = np.linspace(0, 1, num_steps)
            for alpha in alphas:
                z = (1 - alpha) * z1 + alpha * z2
                z = tf.constant(z, dtype=tf.float32)
                
                img = self.generator(z, training=False).numpy()
                all_images.append(img)
        
        return np.concatenate(all_images, axis=0)
    
    def get_model_info(self) -> dict:
        """
        Get information about the model.
        
        Returns:
            Dictionary with model information
        """
        return {
            'model_path': self.model_path,
            'latent_dim': self.latent_dim,
            'input_shape': (self.latent_dim,),
            'output_shape': (64, 64, 3),
            'output_range': [-1, 1],
            'model_summary': self.generator.summary(print_fn=str)
        }


def load_inference_engine(model_path: str) -> InferenceEngine:
    """
    Load inference engine for easy use.
    
    Args:
        model_path: Path to generator model
    
    Returns:
        InferenceEngine instance
    """
    return InferenceEngine(model_path)
