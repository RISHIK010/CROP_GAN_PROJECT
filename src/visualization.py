"""
Visualization utilities for DCGAN training and evaluation.
Includes loss curves, sample grids, latent interpolation, and t-SNE plots.
"""

import os
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
from matplotlib.animation import PillowWriter
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
import pandas as pd
from pathlib import Path


class DCGANVisualizer:
    """Visualization utilities for DCGAN."""
    
    def __init__(self, output_dir: str = "figures"):
        """
        Initialize visualizer.
        
        Args:
            output_dir: Directory to save visualizations
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'losses'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'samples'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'interpolations'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'embeddings'), exist_ok=True)
    
    def plot_training_losses(self, metrics_csv: str, output_file: str = "training_losses.png"):
        """
        Plot training loss curves.
        
        Args:
            metrics_csv: Path to CSV file with metrics
            output_file: Output filename
        """
        df = pd.read_csv(metrics_csv)
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Generator loss
        axes[0, 0].plot(df['epoch'], df['g_loss'], linewidth=2)
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Loss')
        axes[0, 0].set_title('Generator Loss')
        axes[0, 0].grid(alpha=0.3)
        
        # Discriminator loss
        axes[0, 1].plot(df['epoch'], df['d_loss'], color='orange', linewidth=2)
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Loss')
        axes[0, 1].set_title('Discriminator Loss')
        axes[0, 1].grid(alpha=0.3)
        
        # Both losses
        axes[1, 0].plot(df['epoch'], df['g_loss'], label='Generator', linewidth=2)
        axes[1, 0].plot(df['epoch'], df['d_loss'], label='Discriminator', linewidth=2)
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('Loss')
        axes[1, 0].set_title('Combined Loss')
        axes[1, 0].legend()
        axes[1, 0].grid(alpha=0.3)
        
        # Discriminator accuracies
        axes[1, 1].plot(df['epoch'], df['d_real_acc'], label='Real Accuracy', linewidth=2)
        axes[1, 1].plot(df['epoch'], df['d_fake_acc'], label='Fake Accuracy', linewidth=2)
        axes[1, 1].set_xlabel('Epoch')
        axes[1, 1].set_ylabel('Accuracy')
        axes[1, 1].set_title('Discriminator Accuracies')
        axes[1, 1].legend()
        axes[1, 1].grid(alpha=0.3)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'losses', output_file)
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        plt.close()
        
        print(f"Loss curves saved to {output_path}")
    
    def plot_sample_grid(self, images: np.ndarray, output_file: str = "sample_grid.png", title: str = "Generated Samples"):
        """
        Plot grid of images.
        
        Args:
            images: Array of images of shape (N, H, W, C)
            output_file: Output filename
            title: Plot title
        """
        # Denormalize from [-1, 1] to [0, 1]
        images = (images + 1) / 2
        images = np.clip(images, 0, 1)
        
        n_samples = min(len(images), 16)
        n_cols = 4
        n_rows = (n_samples + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(12, 3*n_rows))
        axes = axes.flatten()
        
        for idx in range(n_samples):
            axes[idx].imshow(images[idx])
            axes[idx].axis('off')
        
        for idx in range(n_samples, len(axes)):
            axes[idx].axis('off')
        
        fig.suptitle(title, fontsize=16)
        plt.tight_layout()
        
        output_path = os.path.join(self.output_dir, 'samples', output_file)
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        plt.close()
        
        print(f"Sample grid saved to {output_path}")
    
    def plot_latent_interpolation(
        self,
        generator,
        num_interpolations: int = 10,
        output_file: str = "latent_interpolation.png"
    ):
        """
        Interpolate between latent vectors and visualize generated images.
        
        Args:
            generator: Generator model
            num_interpolations: Number of interpolation steps
            output_file: Output filename
        """
        # Sample two random latent vectors
        z1 = np.random.normal(0, 1, (1, 100))
        z2 = np.random.normal(0, 1, (1, 100))
        
        # Interpolate
        alphas = np.linspace(0, 1, num_interpolations)
        interpolated_z = np.array([
            (1 - alpha) * z1 + alpha * z2 for alpha in alphas
        ])
        
        # Generate images
        z_tensor = tf.constant(interpolated_z, dtype=tf.float32)
        generated_images = generator(z_tensor, training=False).numpy()
        
        # Plot
        fig, axes = plt.subplots(1, num_interpolations, figsize=(16, 2))
        
        for idx, img in enumerate(generated_images):
            img = (img + 1) / 2
            img = np.clip(img, 0, 1)
            
            axes[idx].imshow(img)
            axes[idx].set_title(f'α={alphas[idx]:.1f}')
            axes[idx].axis('off')
        
        plt.suptitle('Latent Space Interpolation', fontsize=14)
        plt.tight_layout()
        
        output_path = os.path.join(self.output_dir, 'interpolations', output_file)
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        plt.close()
        
        print(f"Interpolation plot saved to {output_path}")
    
    def plot_tsne_embeddings(
        self,
        real_images: np.ndarray,
        fake_images: np.ndarray,
        feature_extractor=None,
        output_file: str = "tsne_embeddings.png"
    ):
        """
        Plot t-SNE visualization of real vs fake images.
        
        Args:
            real_images: Real image array
            fake_images: Fake/generated image array
            feature_extractor: Model to extract features
            output_file: Output filename
        """
        # Extract features
        if feature_extractor is not None:
            real_features = feature_extractor.predict(real_images, verbose=0)
            fake_features = feature_extractor.predict(fake_images, verbose=0)
        else:
            # Use simple flattened features if no extractor provided
            real_features = real_images.reshape(len(real_images), -1)
            fake_features = fake_images.reshape(len(fake_images), -1)
        
        # Combine and apply t-SNE
        all_features = np.vstack([real_features, fake_features])
        
        print("Computing t-SNE... (this may take a while)")
        tsne = TSNE(n_components=2, random_state=42, n_iter=1000, perplexity=30)
        embedded = tsne.fit_transform(all_features)
        
        # Plot
        real_embedded = embedded[:len(real_features)]
        fake_embedded = embedded[len(real_features):]
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        ax.scatter(real_embedded[:, 0], real_embedded[:, 1], 
                  c='blue', label='Real', alpha=0.6, s=50)
        ax.scatter(fake_embedded[:, 0], fake_embedded[:, 1], 
                  c='red', label='Generated', alpha=0.6, s=50)
        
        ax.set_xlabel('t-SNE Component 1')
        ax.set_ylabel('t-SNE Component 2')
        ax.set_title('Real vs Generated Images in Latent Space')
        ax.legend()
        ax.grid(alpha=0.3)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'embeddings', output_file)
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        plt.close()
        
        print(f"t-SNE plot saved to {output_path}")
    
    def create_animation(
        self,
        sample_images_dir: str,
        output_file: str = "training_animation.gif",
        fps: int = 2
    ):
        """
        Create GIF animation from sample images across epochs.
        
        Args:
            sample_images_dir: Directory containing sample images per epoch
            output_file: Output filename
            fps: Frames per second
        """
        # Collect sample images sorted by epoch
        sample_files = sorted(Path(sample_images_dir).glob('samples_epoch_*.png'))
        
        if not sample_files:
            print(f"No sample images found in {sample_images_dir}")
            return
        
        # Create animation
        frames = []
        for img_file in sample_files:
            from PIL import Image
            img = Image.open(img_file)
            frames.append(np.array(img))
        
        # Save as GIF
        output_path = os.path.join(self.output_dir, output_file)
        
        try:
            import imageio
            imageio.mimwrite(output_path, frames, fps=fps)
        except ImportError:
            # Fallback: save as individual frames if imageio not available
            print("Warning: imageio not available, saving frames instead of GIF")
            frames_dir = os.path.join(self.output_dir, 'animation_frames')
            os.makedirs(frames_dir, exist_ok=True)
            for idx, frame in enumerate(frames):
                from PIL import Image as PILImage
                PILImage.fromarray(frame).save(
                    os.path.join(frames_dir, f'frame_{idx:03d}.png')
                )
            print(f"Animation frames saved to {frames_dir}")
            return
        
        print(f"Animation saved to {output_path}")
    
    def plot_class_specific_samples(
        self,
        generator,
        class_names: list,
        num_samples_per_class: int = 8,
        output_file: str = "class_samples.png"
    ):
        """
        Plot sample images organized by disease class.
        
        Args:
            generator: Generator model
            class_names: List of class names
            num_samples_per_class: Number of samples per class
            output_file: Output filename
        """
        num_classes = len(class_names)
        fig, axes = plt.subplots(num_classes, num_samples_per_class, 
                                figsize=(16, 4*num_classes))
        
        for class_idx in range(num_classes):
            # Generate samples for this class
            z = np.random.normal(0, 1, (num_samples_per_class, 100))
            z_tensor = tf.constant(z, dtype=tf.float32)
            generated = generator(z_tensor, training=False).numpy()
            
            for sample_idx in range(num_samples_per_class):
                img = (generated[sample_idx] + 1) / 2
                img = np.clip(img, 0, 1)
                
                axes[class_idx, sample_idx].imshow(img)
                axes[class_idx, sample_idx].axis('off')
                
                if sample_idx == 0:
                    axes[class_idx, sample_idx].set_ylabel(class_names[class_idx], 
                                                          fontsize=12)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'samples', output_file)
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        plt.close()
        
        print(f"Class-specific samples saved to {output_path}")
