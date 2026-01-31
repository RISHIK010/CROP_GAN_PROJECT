"""
Discriminator model for DCGAN.
Classifies images as real or fake (generated).
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers


class Discriminator(keras.Model):
    """
    DCGAN Discriminator for 64x64 crop leaf disease images.
    
    Architecture:
    - Input: 64x64x3 image
    - Series of Conv2D blocks with LeakyReLU and Dropout
    - Output: Single scalar in [0, 1] (sigmoid) indicating probability of real
    
    Design choices for leaf images:
    - LeakyReLU(0.2) prevents vanishing gradients
    - Dropout helps prevent overfitting to training data
    - No pooling, only strided convolutions to preserve local details
    """
    
    def __init__(self, channels=64):
        """
        Initialize Discriminator.
        
        Args:
            channels: Base number of channels (default: 64)
        """
        super(Discriminator, self).__init__()
        self.channels = channels
        
        # 64x64x3 -> 32x32x64
        self.conv_1 = layers.Conv2D(
            filters=64,
            kernel_size=4,
            strides=2,
            padding='same',
            use_bias=False
        )
        
        # 32x32x64 -> 16x16x128
        self.conv_2 = layers.Conv2D(
            filters=128,
            kernel_size=4,
            strides=2,
            padding='same',
            use_bias=False
        )
        self.bn_2 = layers.BatchNormalization()
        
        # 16x16x128 -> 8x8x256
        self.conv_3 = layers.Conv2D(
            filters=256,
            kernel_size=4,
            strides=2,
            padding='same',
            use_bias=False
        )
        self.bn_3 = layers.BatchNormalization()
        
        # 8x8x256 -> 4x4x512
        self.conv_4 = layers.Conv2D(
            filters=512,
            kernel_size=4,
            strides=2,
            padding='same',
            use_bias=False
        )
        self.bn_4 = layers.BatchNormalization()
        
        # Flatten and classify
        self.flatten = layers.Flatten()
        self.dense = layers.Dense(1)  # Single output for real/fake classification
    
    def call(self, x, training=False):
        """
        Forward pass.
        
        Args:
            x: Input image of shape (batch_size, 64, 64, 3)
            training: Whether in training mode (for BatchNorm)
        
        Returns:
            Logit output of shape (batch_size, 1)
        """
        # Conv2D blocks with LeakyReLU
        x = self.conv_1(x)
        x = tf.nn.leaky_relu(x, alpha=0.2)
        x = tf.nn.dropout(x, rate=0.2) if training else x
        
        x = self.conv_2(x)
        x = self.bn_2(x, training=training)
        x = tf.nn.leaky_relu(x, alpha=0.2)
        x = tf.nn.dropout(x, rate=0.2) if training else x
        
        x = self.conv_3(x)
        x = self.bn_3(x, training=training)
        x = tf.nn.leaky_relu(x, alpha=0.2)
        x = tf.nn.dropout(x, rate=0.2) if training else x
        
        x = self.conv_4(x)
        x = self.bn_4(x, training=training)
        x = tf.nn.leaky_relu(x, alpha=0.2)
        x = tf.nn.dropout(x, rate=0.2) if training else x
        
        # Flatten and classify
        x = self.flatten(x)
        x = self.dense(x)
        
        return x
    
    def get_config(self):
        """Return model configuration."""
        return {'channels': self.channels}


def build_discriminator(channels=64) -> keras.Model:
    """
    Build Discriminator model using Sequential API for easier saving.
    
    Args:
        channels: Base number of channels
    
    Returns:
        Compiled discriminator model
    """
    model = keras.Sequential([
        # 64x64x3 -> 32x32x64
        layers.Conv2D(64, kernel_size=4, strides=2, padding='same', input_shape=(64, 64, 3), use_bias=False),
        layers.LeakyReLU(0.2),
        layers.Dropout(0.2),
        
        # 32x32x64 -> 16x16x128
        layers.Conv2D(128, kernel_size=4, strides=2, padding='same', use_bias=False),
        layers.BatchNormalization(),
        layers.LeakyReLU(0.2),
        layers.Dropout(0.2),
        
        # 16x16x128 -> 8x8x256
        layers.Conv2D(256, kernel_size=4, strides=2, padding='same', use_bias=False),
        layers.BatchNormalization(),
        layers.LeakyReLU(0.2),
        layers.Dropout(0.2),
        
        # 8x8x256 -> 4x4x512
        layers.Conv2D(512, kernel_size=4, strides=2, padding='same', use_bias=False),
        layers.BatchNormalization(),
        layers.LeakyReLU(0.2),
        layers.Dropout(0.2),
        
        # Flatten and classify
        layers.Flatten(),
        layers.Dense(1)  # Output logit for real/fake classification
    ])
    
    return model
