"""
Combined DCGAN model wrapper.
Manages Generator and Discriminator training together.
"""

import os
import tensorflow as tf
from tensorflow import keras
from typing import Tuple, Optional
import numpy as np

from generator import build_generator
from discriminator import build_discriminator
from utils.logger import get_logger


logger = get_logger(__name__)


class DCGAN(keras.Model):
    """
    DCGAN model combining Generator and Discriminator.
    Handles training loop and loss computation.
    """
    
    def __init__(
        self,
        latent_dim: int = 100,
        generator_channels: int = 64,
        discriminator_channels: int = 64,
        learning_rate_g: float = 0.0002,
        learning_rate_d: float = 0.0002,
        beta1: float = 0.5,
        beta2: float = 0.999
    ):
        """
        Initialize DCGAN.
        
        Args:
            latent_dim: Dimension of latent vector
            generator_channels: Base channels for generator
            discriminator_channels: Base channels for discriminator
            learning_rate_g: Learning rate for generator
            learning_rate_d: Learning rate for discriminator
            beta1, beta2: Adam optimizer parameters
        """
        super(DCGAN, self).__init__()
        
        self.latent_dim = latent_dim
        
        # Build models
        self.generator = build_generator(latent_dim, generator_channels)
        self.discriminator = build_discriminator(discriminator_channels)
        
        # Optimizers with specified learning rates and beta parameters
        self.g_optimizer = keras.optimizers.Adam(
            learning_rate=learning_rate_g,
            beta_1=beta1,
            beta_2=beta2
        )
        self.d_optimizer = keras.optimizers.Adam(
            learning_rate=learning_rate_d,
            beta_1=beta1,
            beta_2=beta2
        )
        
        # Loss function (binary crossentropy for real/fake classification)
        self.loss_fn = keras.losses.BinaryCrossentropy(from_logits=True)
    
    def compile(self, **kwargs):
        """Override compile to set up custom training."""
        super(DCGAN, self).compile(**kwargs)
    
    def train_step(
        self,
        real_images: tf.Tensor,
        smooth_real_labels: float = 0.9,
        label_flip_probability: float = 0.05,
        input_noise_std: float = 0.01,
        gradient_clip: float = 1.0
    ) -> dict:
        """
        Custom training step with training stabilization tricks.
        
        Args:
            real_images: Batch of real images
            smooth_real_labels: Smooth real labels (< 1.0) to prevent overconfidence
            label_flip_probability: Probability to flip real/fake labels
            input_noise_std: Std dev of noise added to discriminator input
            gradient_clip: Gradient clipping threshold
        
        Returns:
            Dictionary with losses
        """
        batch_size = tf.shape(real_images)[0]
        
        # Sample random latent vectors
        random_latent_vectors = tf.random.normal(shape=(batch_size, self.latent_dim))
        
        # ============ Train Discriminator ============
        with tf.GradientTape() as tape:
            # Generate fake images
            fake_images = self.generator(random_latent_vectors, training=True)
            
            # Add noise to inputs for stability
            real_noisy = real_images + tf.random.normal(
                shape=tf.shape(real_images),
                stddev=input_noise_std
            )
            fake_noisy = fake_images + tf.random.normal(
                shape=tf.shape(fake_images),
                stddev=input_noise_std
            )
            
            # Discriminator predictions
            d_real_logits = self.discriminator(real_noisy, training=True)
            d_fake_logits = self.discriminator(fake_noisy, training=True)
            
            # Labels with smoothing and optional flipping
            real_labels = tf.ones_like(d_real_logits) * smooth_real_labels
            fake_labels = tf.zeros_like(d_fake_logits)
            
            # Label flipping for stability
            if label_flip_probability > 0:
                flip_mask_real = tf.random.uniform(
                    shape=tf.shape(real_labels)
                ) < label_flip_probability
                flip_mask_fake = tf.random.uniform(
                    shape=tf.shape(fake_labels)
                ) < label_flip_probability
                
                real_labels = tf.where(
                    flip_mask_real,
                    1.0 - real_labels,
                    real_labels
                )
                fake_labels = tf.where(
                    flip_mask_fake,
                    1.0 - fake_labels,
                    fake_labels
                )
            
            # Discriminator loss
            d_loss_real = self.loss_fn(real_labels, d_real_logits)
            d_loss_fake = self.loss_fn(fake_labels, d_fake_logits)
            d_loss = d_loss_real + d_loss_fake
        
        # Backprop and optimize discriminator
        d_gradients = tape.gradient(d_loss, self.discriminator.trainable_weights)
        
        # Gradient clipping
        d_gradients = [
            tf.clip_by_norm(g, gradient_clip) if g is not None else g
            for g in d_gradients
        ]
        
        self.d_optimizer.apply_gradients(
            zip(d_gradients, self.discriminator.trainable_weights)
        )
        
        # ============ Train Generator ============
        with tf.GradientTape() as tape:
            # Generate fake images
            fake_images = self.generator(random_latent_vectors, training=True)
            
            # Discriminator prediction
            d_fake_logits = self.discriminator(fake_images, training=True)
            
            # Generator loss (wants D to classify fake as real, i.e., label = 1)
            real_labels = tf.ones_like(d_fake_logits)
            g_loss = self.loss_fn(real_labels, d_fake_logits)
        
        # Backprop and optimize generator
        g_gradients = tape.gradient(g_loss, self.generator.trainable_weights)
        
        # Gradient clipping
        g_gradients = [
            tf.clip_by_norm(g, gradient_clip) if g is not None else g
            for g in g_gradients
        ]
        
        self.g_optimizer.apply_gradients(
            zip(g_gradients, self.generator.trainable_weights)
        )
        
        # Compute accuracies for monitoring
        d_real_accuracy = tf.reduce_mean(
            tf.cast(d_real_logits > 0, tf.float32)
        )
        d_fake_accuracy = tf.reduce_mean(
            tf.cast(d_fake_logits < 0, tf.float32)
        )
        
        return {
            'g_loss': g_loss,
            'd_loss': d_loss,
            'd_real_accuracy': d_real_accuracy,
            'd_fake_accuracy': d_fake_accuracy
        }
    
    def generate_images(self, num_images: int = 16) -> tf.Tensor:
        """
        Generate synthetic images.
        
        Args:
            num_images: Number of images to generate
        
        Returns:
            Tensor of shape (num_images, 64, 64, 3) in [-1, 1]
        """
        latent_vectors = tf.random.normal(shape=(num_images, self.latent_dim))
        return self.generator(latent_vectors, training=False)
    
    def save_weights_and_models(self, checkpoint_dir: str, epoch: int):
        """
        Save model weights and full models.
        
        Args:
            checkpoint_dir: Directory to save checkpoints
            epoch: Current epoch number
        """
        os.makedirs(checkpoint_dir, exist_ok=True)
        
        # Save weights
        g_weights_path = os.path.join(checkpoint_dir, f'G_weights_epoch_{epoch:03d}.h5')
        d_weights_path = os.path.join(checkpoint_dir, f'D_weights_epoch_{epoch:03d}.h5')
        
        self.generator.save_weights(g_weights_path)
        self.discriminator.save_weights(d_weights_path)
        
        # Save full models
        g_model_path = os.path.join(checkpoint_dir, f'G_model_epoch_{epoch:03d}.keras')
        d_model_path = os.path.join(checkpoint_dir, f'D_model_epoch_{epoch:03d}.keras')
        
        self.generator.save(g_model_path)
        self.discriminator.save(d_model_path)
        
        logger.info(f"Saved models for epoch {epoch}")
    
    def load_weights(self, checkpoint_dir: str, epoch: int):
        """
        Load model weights from checkpoint.
        
        Args:
            checkpoint_dir: Directory containing checkpoints
            epoch: Epoch number to load
        """
        g_weights_path = os.path.join(checkpoint_dir, f'G_weights_epoch_{epoch:03d}.h5')
        d_weights_path = os.path.join(checkpoint_dir, f'D_weights_epoch_{epoch:03d}.h5')
        
        if os.path.exists(g_weights_path):
            self.generator.load_weights(g_weights_path)
            logger.info(f"Loaded generator weights from epoch {epoch}")
        
        if os.path.exists(d_weights_path):
            self.discriminator.load_weights(d_weights_path)
            logger.info(f"Loaded discriminator weights from epoch {epoch}")
