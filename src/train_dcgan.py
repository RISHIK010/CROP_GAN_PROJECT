"""
DCGAN Training Pipeline
Trains the generator and discriminator on crop leaf disease images.
"""

import os
import sys
import tensorflow as tf
import numpy as np
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from dcgan_model import DCGAN
from data_loader import get_dataset
from utils.config import Config
from utils.logger import get_logger
from utils.metrics import MetricsTracker


logger = get_logger(__name__)


class DCGANTrainer:
    """Trainer class for DCGAN with comprehensive logging and checkpointing."""
    
    def __init__(self, config: Config, output_dir: str = "outputs"):
        """
        Initialize trainer.
        
        Args:
            config: Config object with all hyperparameters
            output_dir: Directory for outputs (checkpoints, samples, logs)
        """
        self.config = config
        self.output_dir = output_dir
        
        # Create directories
        self.checkpoint_dir = os.path.join(output_dir, "checkpoints")
        self.samples_dir = os.path.join(output_dir, "samples")
        self.logs_dir = os.path.join(output_dir, "logs")
        
        for dir_path in [self.checkpoint_dir, self.samples_dir, self.logs_dir]:
            os.makedirs(dir_path, exist_ok=True)
        
        # Initialize model
        self.model = DCGAN(
            latent_dim=config.gan_config.latent_dim,
            generator_channels=config.gan_config.generator_channels,
            discriminator_channels=config.gan_config.discriminator_channels,
            learning_rate_g=config.train_config.learning_rate_g,
            learning_rate_d=config.train_config.learning_rate_d,
            beta1=config.train_config.beta1,
            beta2=config.train_config.beta2
        )
        
        # Metrics tracker
        self.metrics_tracker = MetricsTracker()
        
        logger.info("DCGANTrainer initialized")
        logger.info(f"Output directory: {self.output_dir}")
    
    def train(self, disease_class: str = None, resume_from_epoch: int = None):
        """
        Train DCGAN on crop leaf disease images.
        
        Args:
            disease_class: Specific disease class to train on (None for all)
            resume_from_epoch: Epoch to resume training from (for checkpointing)
        """
        # Load data
        logger.info("Loading training data...")
        train_dataset = get_dataset(
            dataset_path=self.config.data_config.dataset_path,
            split='train',
            batch_size=self.config.data_config.batch_size,
            image_size=self.config.data_config.image_size,
            disease_class=disease_class,
            augmentation=self.config.data_config.augmentation
        )
        
        val_dataset = get_dataset(
            dataset_path=self.config.data_config.dataset_path,
            split='val',
            batch_size=self.config.data_config.batch_size,
            image_size=self.config.data_config.image_size,
            disease_class=disease_class,
            augmentation=False
        )
        
        # Resume from checkpoint if specified
        start_epoch = 0
        if resume_from_epoch is not None:
            self.model.load_weights(self.checkpoint_dir, resume_from_epoch)
            start_epoch = resume_from_epoch + 1
            logger.info(f"Resumed training from epoch {start_epoch}")
        
        num_epochs = self.config.train_config.num_epochs
        steps_per_epoch = len(train_dataset)
        
        logger.info(f"Training for {num_epochs} epochs, {steps_per_epoch} steps/epoch")
        
        # Training loop
        for epoch in range(start_epoch, num_epochs):
            logger.info(f"\n{'='*60}")
            logger.info(f"Epoch {epoch + 1}/{num_epochs}")
            logger.info(f"{'='*60}")
            
            epoch_losses = {
                'g_loss': [],
                'd_loss': [],
                'd_real_acc': [],
                'd_fake_acc': []
            }
            
            # Train on batches
            for step, real_images in enumerate(train_dataset):
                # Ensure images are in [-1, 1]
                real_images = tf.cast(real_images, tf.float32)
                
                # Training step
                losses = self.model.train_step(
                    real_images=real_images,
                    smooth_real_labels=self.config.train_config.smooth_real_labels,
                    label_flip_probability=self.config.train_config.label_flip_probability,
                    input_noise_std=self.config.train_config.input_noise_std,
                    gradient_clip=self.config.train_config.gradient_clip
                )
                
                # Track losses
                for key in epoch_losses:
                    epoch_losses[key].append(float(losses[key]))
                
                # Log progress
                if (step + 1) % self.config.train_config.log_interval == 0:
                    avg_g_loss = np.mean(epoch_losses['g_loss'][-self.config.train_config.log_interval:])
                    avg_d_loss = np.mean(epoch_losses['d_loss'][-self.config.train_config.log_interval:])
                    avg_d_real_acc = np.mean(epoch_losses['d_real_acc'][-self.config.train_config.log_interval:])
                    avg_d_fake_acc = np.mean(epoch_losses['d_fake_acc'][-self.config.train_config.log_interval:])
                    
                    logger.info(
                        f"Step {step + 1}/{steps_per_epoch} - "
                        f"G_loss: {avg_g_loss:.4f}, D_loss: {avg_d_loss:.4f}, "
                        f"D_real_acc: {avg_d_real_acc:.4f}, D_fake_acc: {avg_d_fake_acc:.4f}"
                    )
            
            # Epoch summary
            epoch_g_loss = np.mean(epoch_losses['g_loss'])
            epoch_d_loss = np.mean(epoch_losses['d_loss'])
            epoch_d_real_acc = np.mean(epoch_losses['d_real_acc'])
            epoch_d_fake_acc = np.mean(epoch_losses['d_fake_acc'])
            
            # Update metrics tracker
            self.metrics_tracker.update_losses(epoch_g_loss, epoch_d_loss)
            self.metrics_tracker.update_accuracies(epoch_d_real_acc, epoch_d_fake_acc)
            
            logger.info(
                f"Epoch {epoch + 1} Summary - "
                f"G_loss: {epoch_g_loss:.4f}, D_loss: {epoch_d_loss:.4f}, "
                f"D_real_acc: {epoch_d_real_acc:.4f}, D_fake_acc: {epoch_d_fake_acc:.4f}"
            )
            
            # Validation
            if val_dataset is not None:
                val_losses = self._validate(val_dataset)
                logger.info(f"Validation - G_loss: {val_losses['g_loss']:.4f}, D_loss: {val_losses['d_loss']:.4f}")
            
            # Save checkpoint
            if (epoch + 1) % self.config.train_config.save_interval == 0:
                self.model.save_weights_and_models(self.checkpoint_dir, epoch + 1)
            
            # Save sample images
            self._save_sample_images(epoch + 1)
        
        # Save final metrics
        self.metrics_tracker.save_to_csv(os.path.join(self.logs_dir, "training_metrics.csv"))
        logger.info("Training completed!")
        logger.info(f"Metrics saved to {os.path.join(self.logs_dir, 'training_metrics.csv')}")
    
    def _validate(self, val_dataset) -> dict:
        """
        Validate model on validation set.
        
        Args:
            val_dataset: Validation dataset
        
        Returns:
            Dictionary with validation losses
        """
        val_g_losses = []
        val_d_losses = []
        
        for real_images in val_dataset:
            real_images = tf.cast(real_images, tf.float32)
            batch_size = tf.shape(real_images)[0]
            
            # Generate fake images
            random_latent_vectors = tf.random.normal(shape=(batch_size, self.model.latent_dim))
            fake_images = self.model.generator(random_latent_vectors, training=False)
            
            # Compute losses
            d_real_logits = self.model.discriminator(real_images, training=False)
            d_fake_logits = self.model.discriminator(fake_images, training=False)
            
            real_labels = tf.ones_like(d_real_logits) * self.config.train_config.smooth_real_labels
            fake_labels = tf.zeros_like(d_fake_logits)
            
            d_loss_real = self.model.loss_fn(real_labels, d_real_logits)
            d_loss_fake = self.model.loss_fn(fake_labels, d_fake_logits)
            d_loss = d_loss_real + d_loss_fake
            
            g_loss = self.model.loss_fn(tf.ones_like(d_fake_logits), d_fake_logits)
            
            val_g_losses.append(float(g_loss))
            val_d_losses.append(float(d_loss))
        
        return {
            'g_loss': np.mean(val_g_losses) if val_g_losses else 0,
            'd_loss': np.mean(val_d_losses) if val_d_losses else 0
        }
    
    def _save_sample_images(self, epoch: int, num_samples: int = 16):
        """
        Generate and save sample images.
        
        Args:
            epoch: Current epoch number
            num_samples: Number of samples to generate
        """
        generated_images = self.model.generate_images(num_samples)
        
        # Denormalize from [-1, 1] to [0, 255]
        generated_images = ((generated_images + 1) / 2 * 255).numpy().astype(np.uint8)
        
        # Save as grid
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(4, 4, figsize=(8, 8))
        
        for idx, ax in enumerate(axes.flat):
            if idx < num_samples:
                ax.imshow(generated_images[idx])
            ax.axis('off')
        
        plt.tight_layout()
        sample_path = os.path.join(self.samples_dir, f'samples_epoch_{epoch:03d}.png')
        plt.savefig(sample_path, dpi=100, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Saved sample images to {sample_path}")


def main():
    """Main training script."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Train DCGAN on crop leaf disease images')
    parser.add_argument('--config-dir', type=str, default='configs',
                        help='Directory containing config files')
    parser.add_argument('--output-dir', type=str, default='outputs',
                        help='Output directory for checkpoints and samples')
    parser.add_argument('--disease-class', type=str, default=None,
                        help='Specific disease class to train on')
    parser.add_argument('--resume-epoch', type=int, default=None,
                        help='Resume training from specific epoch')
    
    args = parser.parse_args()
    
    # Load config
    config = Config(args.config_dir)
    logger.info("Configuration loaded:")
    logger.info(config)
    
    # Create trainer and train
    trainer = DCGANTrainer(config, args.output_dir)
    trainer.train(
        disease_class=args.disease_class,
        resume_from_epoch=args.resume_epoch
    )


if __name__ == '__main__':
    main()
