"""
Data loading and preprocessing for crop leaf disease images.
Uses TensorFlow/Keras for consistency with the rest of the project.
"""

import yaml
import os
import numpy as np
import tensorflow as tf
from pathlib import Path
from typing import Tuple, Optional


def load_and_preprocess_image(
    image_path: str,
    image_size: int = 64,
    normalize_range: list = [-1, 1]
) -> tf.Tensor:
    """
    Load and preprocess a single image.
    
    Args:
        image_path: Path to image file
        image_size: Target image size
        normalize_range: Normalization range (default: [-1, 1] for tanh)
    
    Returns:
        Preprocessed image tensor
    """
    # Read image
    image = tf.io.read_file(image_path)
    image = tf.image.decode_jpeg(image, channels=3)
    
    # Resize
    image = tf.image.resize(image, [image_size, image_size])
    
    # Normalize to [-1, 1] for tanh activation
    if normalize_range == [-1, 1]:
        image = image / 127.5 - 1.0
    else:
        image = image / 255.0
    
    return image


def get_dataset(
    dataset_path: str = "data/real",
    split: str = "train",
    batch_size: int = 32,
    image_size: int = 64,
    disease_class: Optional[str] = None,
    augmentation: bool = True
) -> tf.data.Dataset:
    """
    Create TensorFlow dataset from image directory.
    
    Args:
        dataset_path: Path to dataset root (contains train/val/test subdirs)
        split: "train", "val", or "test"
        batch_size: Batch size
        image_size: Image size (will be resized to image_size x image_size)
        disease_class: Optional specific disease class to load
        augmentation: Whether to apply data augmentation
    
    Returns:
        TensorFlow dataset
    """
    # Construct path
    split_path = os.path.join(dataset_path, split)
    
    if not os.path.exists(split_path):
        raise FileNotFoundError(f"Dataset path not found: {split_path}")
    
    # Get all image paths
    image_paths = []
    class_names = []
    class_to_idx = {}
    idx = 0
    
    # Iterate through disease class directories
    for disease_dir in sorted(os.listdir(split_path)):
        disease_path = os.path.join(split_path, disease_dir)
        
        if not os.path.isdir(disease_path):
            continue
        
        # Filter by disease class if specified
        if disease_class is not None and disease_dir != disease_class:
            continue
        
        if disease_dir not in class_to_idx:
            class_to_idx[disease_dir] = idx
            class_names.append(disease_dir)
            idx += 1
        
        # Get all images in this disease directory
        for image_file in os.listdir(disease_path):
            if image_file.lower().endswith(('.jpg', '.jpeg', '.png')):
                image_paths.append((
                    os.path.join(disease_path, image_file),
                    class_to_idx[disease_dir]
                ))
    
    if not image_paths:
        raise ValueError(f"No images found in {split_path}")
    
    # Separate paths and labels
    paths = [p[0] for p in image_paths]
    labels = [p[1] for p in image_paths]
    
    # Create dataset
    dataset = tf.data.Dataset.from_tensor_slices((paths, labels))
    
    # Load and preprocess images
    def load_image(path, label):
        image = load_and_preprocess_image(path, image_size)
        return image, label
    
    dataset = dataset.map(load_image, num_parallel_calls=tf.data.AUTOTUNE)
    
    # Apply augmentation for training
    if augmentation and split == "train":
        def augment_image(image, label):
            # Random horizontal flip
            image = tf.image.random_flip_left_right(image)
            # Random brightness
            image = tf.image.random_brightness(image, 0.1)
            # Random contrast
            image = tf.image.random_contrast(image, 0.9, 1.1)
            return image, label
        
        dataset = dataset.map(augment_image, num_parallel_calls=tf.data.AUTOTUNE)
    
    # Batch and prefetch
    dataset = dataset.batch(batch_size)
    dataset = dataset.prefetch(tf.data.AUTOTUNE)
    
    return dataset


def get_dataloaders(config_path, batch_size=64):
    """Legacy function for backward compatibility with PyTorch-style API."""
    # Load YAML config
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    dataset_root = config.get("dataset_path", "data/real")
    image_size = config.get("image_size", 64)
    
    # Create datasets
    train_dataset = get_dataset(
        dataset_path=dataset_root,
        split="train",
        batch_size=batch_size,
        image_size=image_size,
        augmentation=True
    )
    
    val_dataset = get_dataset(
        dataset_path=dataset_root,
        split="val",
        batch_size=batch_size,
        image_size=image_size,
        augmentation=False
    )
    
    test_dataset = get_dataset(
        dataset_path=dataset_root,
        split="test",
        batch_size=batch_size,
        image_size=image_size,
        augmentation=False
    )

    return train_dataset, val_dataset, test_dataset
