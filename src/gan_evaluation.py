"""
GAN-level evaluation metrics and utilities.
Computes Inception Score (IS), FID, and memorization checks.
"""

import os
import numpy as np
import tensorflow as tf
from typing import Tuple, List
from pathlib import Path
import matplotlib.pyplot as plt
from sklearn.metrics.pairwise import euclidean_distances

from utils.metrics import calculate_inception_score, calculate_fid


class GANEvaluator:
    """Evaluate DCGAN quality using multiple metrics."""
    
    def __init__(self, real_images_dir: str, checkpoint_dir: str, device: str = 'cuda'):
        """
        Initialize GAN evaluator.
        
        Args:
            real_images_dir: Directory containing real images for FID computation
            checkpoint_dir: Directory containing saved models
            device: Device to use ('cuda' or 'cpu')
        """
        self.real_images_dir = real_images_dir
        self.checkpoint_dir = checkpoint_dir
        self.device = device
        
        # Load pre-trained feature extractor (using MobileNetV2)
        self.feature_extractor = self._build_feature_extractor()
        
        # Cache for real image features
        self._real_features_cache = None
    
    def _build_feature_extractor(self) -> tf.keras.Model:
        """Build feature extractor based on MobileNetV2."""
        base_model = tf.keras.applications.MobileNetV2(
            input_shape=(64, 64, 3),
            include_top=False,
            weights='imagenet'
        )
        base_model.trainable = False
        
        # Create model that outputs features before global pooling
        model = tf.keras.Sequential([
            tf.keras.layers.Input(shape=(64, 64, 3)),
            base_model,
            tf.keras.layers.GlobalAveragePooling2D()
        ])
        
        return model
    
    def _load_real_images(self, num_images: int = 1000) -> Tuple[np.ndarray, np.ndarray]:
        """
        Load real images from directory.
        
        Args:
            num_images: Number of real images to load
        
        Returns:
            Tuple of (image_array, feature_array)
        """
        images = []
        
        # Collect all image files
        image_files = []
        for ext in ['*.jpg', '*.jpeg', '*.png']:
            image_files.extend(Path(self.real_images_dir).rglob(ext))
        
        # Load images
        for idx, img_file in enumerate(image_files[:num_images]):
            img = tf.keras.preprocessing.image.load_img(
                str(img_file),
                target_size=(64, 64)
            )
            img_array = tf.keras.preprocessing.image.img_to_array(img) / 255.0
            # Denormalize if needed
            img_array = img_array * 2.0 - 1.0  # To [-1, 1]
            images.append(img_array)
        
        images = np.array(images)
        
        # Extract features
        features = self.feature_extractor.predict(images, verbose=0)
        
        return images, features
    
    def compute_inception_score(self, generator, num_samples: int = 5000) -> Tuple[float, float]:
        """
        Compute Inception Score.
        
        Args:
            generator: Generator model
            num_samples: Number of samples to generate
        
        Returns:
            Tuple of (mean_is, std_is)
        """
        generated_images = []
        batch_size = 100
        
        for _ in range(num_samples // batch_size):
            z = np.random.normal(0, 1, (batch_size, 100))
            z = tf.constant(z, dtype=tf.float32)
            imgs = generator(z, training=False)
            generated_images.append(imgs.numpy())
        
        generated_images = np.concatenate(generated_images, axis=0)[:num_samples]
        
        # Get predictions from inception network (using feature extractor as proxy)
        predictions = self.feature_extractor.predict(generated_images, verbose=0)
        
        # Softmax for IS computation (approximate)
        predictions = tf.nn.softmax(predictions).numpy()
        
        return calculate_inception_score(predictions)
    
    def compute_fid(self, generator, num_samples: int = 5000) -> float:
        """
        Compute Fréchet Inception Distance (FID).
        
        Args:
            generator: Generator model
            num_samples: Number of samples to generate
        
        Returns:
            FID score (lower is better)
        """
        # Load real images and their features
        if self._real_features_cache is None:
            _, real_features = self._load_real_images(num_samples)
            self._real_features_cache = real_features
        else:
            real_features = self._real_features_cache
        
        # Generate fake images and extract features
        generated_images = []
        batch_size = 100
        
        for _ in range(num_samples // batch_size):
            z = np.random.normal(0, 1, (batch_size, 100))
            z = tf.constant(z, dtype=tf.float32)
            imgs = generator(z, training=False)
            generated_images.append(imgs.numpy())
        
        generated_images = np.concatenate(generated_images, axis=0)[:num_samples]
        fake_features = self.feature_extractor.predict(generated_images, verbose=0)
        
        return calculate_fid(real_features, fake_features)
    
    def memorization_check(self, generator, num_generated: int = 100) -> dict:
        """
        Check if generator memorizes training data.
        Uses nearest neighbor comparison in feature space.
        
        Args:
            generator: Generator model
            num_generated: Number of generated samples to check
        
        Returns:
            Dictionary with memorization statistics
        """
        # Load real images
        real_images, real_features = self._load_real_images()
        
        # Generate fake images
        z = np.random.normal(0, 1, (num_generated, 100))
        z = tf.constant(z, dtype=tf.float32)
        fake_images = generator(z, training=False).numpy()
        fake_features = self.feature_extractor.predict(fake_images, verbose=0)
        
        # Compute distances
        distances = euclidean_distances(fake_features, real_features)
        nearest_distances = np.min(distances, axis=1)
        
        # Statistics
        stats = {
            'mean_nearest_distance': float(np.mean(nearest_distances)),
            'std_nearest_distance': float(np.std(nearest_distances)),
            'min_nearest_distance': float(np.min(nearest_distances)),
            'max_nearest_distance': float(np.max(nearest_distances)),
            'percentage_very_close': float(np.sum(nearest_distances < 0.1) / num_generated * 100)
        }
        
        return stats
    
    def visualize_comparisons(
        self,
        generator,
        output_path: str,
        num_samples: int = 8
    ):
        """
        Visualize generated vs real nearest neighbor images.
        
        Args:
            generator: Generator model
            output_path: Path to save visualization
            num_samples: Number of samples to visualize
        """
        # Load real images
        real_images, real_features = self._load_real_images()
        
        # Generate fake images
        z = np.random.normal(0, 1, (num_samples, 100))
        z = tf.constant(z, dtype=tf.float32)
        fake_images = generator(z, training=False).numpy()
        fake_features = self.feature_extractor.predict(fake_images, verbose=0)
        
        # Find nearest real images
        distances = euclidean_distances(fake_features, real_features)
        nearest_indices = np.argmin(distances, axis=1)
        
        # Visualize
        fig, axes = plt.subplots(num_samples, 2, figsize=(8, 4 * num_samples))
        
        for idx in range(num_samples):
            # Generated image
            gen_img = (fake_images[idx] + 1) / 2  # Denormalize
            axes[idx, 0].imshow(np.clip(gen_img, 0, 1))
            axes[idx, 0].set_title('Generated')
            axes[idx, 0].axis('off')
            
            # Nearest real image
            real_img = (real_images[nearest_indices[idx]] + 1) / 2  # Denormalize
            axes[idx, 1].imshow(np.clip(real_img, 0, 1))
            axes[idx, 1].set_title('Nearest Real')
            axes[idx, 1].axis('off')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        plt.close()
