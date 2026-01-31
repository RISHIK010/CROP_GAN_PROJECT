"""
Generator model for DCGAN.
Generates synthetic crop leaf disease images from latent vectors.
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers


class Generator(keras.Model):
    """
    DCGAN Generator for 64x64 crop leaf disease images.
    
    Architecture:
    - Input: 100-dim latent vector z ~ N(0, I)
    - Dense layer to expand to 4x4x512 feature map
    - Series of ConvTranspose2D blocks with BatchNorm and ReLU
    - Output: 64x64x3 image in range [-1, 1] (tanh)
    """
    
    def __init__(self, latent_dim=100, channels=64):
        """
        Initialize Generator.
        
        Args:
            latent_dim: Dimension of latent vector (default: 100)
            channels: Base number of channels (default: 64)
        """
        super(Generator, self).__init__()
        self.latent_dim = latent_dim
        self.channels = channels
        
        # Dense layer to project latent vector to spatial feature map
        # 4x4x512 spatial dimensions
        self.dense = layers.Dense(4 * 4 * 512, input_dim=latent_dim)
        self.reshape = layers.Reshape((4, 4, 512))
        
        # ConvTranspose2D blocks for upsampling
        # 4x4x512 -> 8x8x256
        self.conv_transpose_1 = layers.ConvTranspose2D(
            filters=256,
            kernel_size=4,
            strides=2,
            padding='same',
            use_bias=False
        )
        self.bn_1 = layers.BatchNormalization()
        
        # 8x8x256 -> 16x16x128
        self.conv_transpose_2 = layers.ConvTranspose2D(
            filters=128,
            kernel_size=4,
            strides=2,
            padding='same',
            use_bias=False
        )
        self.bn_2 = layers.BatchNormalization()
        
        # 16x16x128 -> 32x32x64
        self.conv_transpose_3 = layers.ConvTranspose2D(
            filters=64,
            kernel_size=4,
            strides=2,
            padding='same',
            use_bias=False
        )
        self.bn_3 = layers.BatchNormalization()
        
        # 32x32x64 -> 64x64x3
        self.conv_transpose_4 = layers.ConvTranspose2D(
            filters=3,
            kernel_size=4,
            strides=2,
            padding='same',
            use_bias=True
        )
    
    def call(self, z, training=False):
        """
        Forward pass.
        
        Args:
            z: Latent vector of shape (batch_size, latent_dim)
            training: Whether in training mode (for BatchNorm)
        
        Returns:
            Generated image of shape (batch_size, 64, 64, 3) in [-1, 1]
        """
        # Project and reshape
        x = self.dense(z)
        x = self.reshape(x)
        
        # Upsample with ConvTranspose2D blocks
        x = self.conv_transpose_1(x)
        x = self.bn_1(x, training=training)
        x = tf.nn.relu(x)
        
        x = self.conv_transpose_2(x)
        x = self.bn_2(x, training=training)
        x = tf.nn.relu(x)
        
        x = self.conv_transpose_3(x)
        x = self.bn_3(x, training=training)
        x = tf.nn.relu(x)
        
        x = self.conv_transpose_4(x)
        x = tf.nn.tanh(x)  # Output in [-1, 1]
        
        return x
    
    def get_config(self):
        """Return model configuration."""
        return {
            'latent_dim': self.latent_dim,
            'channels': self.channels
        }


def build_generator(latent_dim=100, channels=64) -> keras.Model:
    """
    Build Generator model using Sequential API for easier saving.
    
    Args:
        latent_dim: Dimension of latent vector
        channels: Base number of channels
    
    Returns:
        Compiled generator model
    """
    model = keras.Sequential([
        # Dense layer: 100 -> 4x4x512
        layers.Dense(4 * 4 * 512, input_dim=latent_dim),
        layers.Reshape((4, 4, 512)),
        
        # 4x4 -> 8x8
        layers.ConvTranspose2D(256, kernel_size=4, strides=2, padding='same', use_bias=False),
        layers.BatchNormalization(),
        layers.ReLU(),
        
        # 8x8 -> 16x16
        layers.ConvTranspose2D(128, kernel_size=4, strides=2, padding='same', use_bias=False),
        layers.BatchNormalization(),
        layers.ReLU(),
        
        # 16x16 -> 32x32
        layers.ConvTranspose2D(64, kernel_size=4, strides=2, padding='same', use_bias=False),
        layers.BatchNormalization(),
        layers.ReLU(),
        
        # 32x32 -> 64x64 with 3 channels
        layers.ConvTranspose2D(3, kernel_size=4, strides=2, padding='same', use_bias=True),
        layers.Activation('tanh')  # Output in [-1, 1]
    ])
    
    return model
