"""
Classifier training for evaluating impact of synthetic data augmentation.
Trains a disease classifier on real and synthetic images.
"""

import os
import numpy as np
import tensorflow as tf
from pathlib import Path
import matplotlib.pyplot as plt
from tensorflow.keras import layers, models
from sklearn.metrics import confusion_matrix, classification_report

from utils.metrics import compute_classifier_metrics


class DiseaseClassifier:
    """Simple CNN classifier for crop leaf diseases."""
    
    def __init__(self, num_classes: int, input_shape: tuple = (64, 64, 3)):
        """
        Initialize classifier.
        
        Args:
            num_classes: Number of disease classes
            input_shape: Input image shape
        """
        self.num_classes = num_classes
        self.input_shape = input_shape
        self.model = self._build_model()
    
    def _build_model(self) -> tf.keras.Model:
        """Build classifier model."""
        model = models.Sequential([
            # Block 1
            layers.Conv2D(32, (3, 3), activation='relu', padding='same',
                         input_shape=self.input_shape),
            layers.BatchNormalization(),
            layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Block 2
            layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Block 3
            layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Fully connected layers
            layers.Flatten(),
            layers.Dense(256, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            layers.Dense(self.num_classes, activation='softmax')
        ])
        
        return model
    
    def compile(self, learning_rate: float = 0.001):
        """Compile model."""
        optimizer = tf.keras.optimizers.Adam(learning_rate=learning_rate)
        self.model.compile(
            optimizer=optimizer,
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
    
    def train(
        self,
        train_dataset,
        val_dataset,
        epochs: int = 50,
        callbacks=None
    ):
        """
        Train classifier.
        
        Args:
            train_dataset: Training dataset
            val_dataset: Validation dataset
            epochs: Number of epochs
            callbacks: List of callbacks
        
        Returns:
            Training history
        """
        return self.model.fit(
            train_dataset,
            validation_data=val_dataset,
            epochs=epochs,
            callbacks=callbacks or [],
            verbose=1
        )
    
    def evaluate(self, test_dataset):
        """
        Evaluate classifier on test set.
        
        Args:
            test_dataset: Test dataset
        
        Returns:
            Loss and accuracy
        """
        return self.model.evaluate(test_dataset)
    
    def predict(self, images):
        """
        Predict disease classes.
        
        Args:
            images: Array of images
        
        Returns:
            Predictions and probabilities
        """
        probs = self.model.predict(images)
        predictions = np.argmax(probs, axis=1)
        return predictions, probs


class ClassifierTrainer:
    """Trainer for disease classifier with synthetic data augmentation."""
    
    def __init__(self, num_classes: int, class_names: list, output_dir: str = "classifier_outputs"):
        """
        Initialize trainer.
        
        Args:
            num_classes: Number of disease classes
            class_names: Names of classes
            output_dir: Output directory
        """
        self.num_classes = num_classes
        self.class_names = class_names
        self.output_dir = output_dir
        
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'models'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'plots'), exist_ok=True)
    
    def train_classifier(
        self,
        train_dataset,
        val_dataset,
        test_dataset,
        epochs: int = 50,
        model_name: str = "classifier",
        learning_rate: float = 0.001
    ):
        """
        Train classifier.
        
        Args:
            train_dataset: Training dataset
            val_dataset: Validation dataset
            test_dataset: Test dataset
            epochs: Number of epochs
            model_name: Name for saving model
            learning_rate: Learning rate
        
        Returns:
            Trained classifier model and history
        """
        # Build and compile model
        classifier = DiseaseClassifier(self.num_classes)
        classifier.compile(learning_rate=learning_rate)
        
        # Callbacks
        callbacks = [
            tf.keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True
            ),
            tf.keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=5,
                min_lr=1e-7
            )
        ]
        
        # Train
        print(f"\nTraining {model_name}...")
        history = classifier.train(
            train_dataset,
            val_dataset,
            epochs=epochs,
            callbacks=callbacks
        )
        
        # Evaluate on test set
        test_loss, test_accuracy = classifier.evaluate(test_dataset)
        print(f"\nTest Accuracy: {test_accuracy:.4f}")
        
        # Save model
        model_path = os.path.join(self.output_dir, 'models', f'{model_name}.keras')
        classifier.model.save(model_path)
        print(f"Model saved to {model_path}")
        
        return classifier, history, test_accuracy
    
    def plot_training_history(self, history, output_name: str = "training_history"):
        """
        Plot training history.
        
        Args:
            history: Training history object
            output_name: Name for output file
        """
        fig, axes = plt.subplots(1, 2, figsize=(14, 4))
        
        # Accuracy
        axes[0].plot(history.history['accuracy'], label='Train Accuracy')
        axes[0].plot(history.history['val_accuracy'], label='Val Accuracy')
        axes[0].set_xlabel('Epoch')
        axes[0].set_ylabel('Accuracy')
        axes[0].set_title('Model Accuracy')
        axes[0].legend()
        axes[0].grid()
        
        # Loss
        axes[1].plot(history.history['loss'], label='Train Loss')
        axes[1].plot(history.history['val_loss'], label='Val Loss')
        axes[1].set_xlabel('Epoch')
        axes[1].set_ylabel('Loss')
        axes[1].set_title('Model Loss')
        axes[1].legend()
        axes[1].grid()
        
        plot_path = os.path.join(self.output_dir, 'plots', f'{output_name}.png')
        plt.savefig(plot_path, dpi=100, bbox_inches='tight')
        plt.close()
        
        print(f"Plot saved to {plot_path}")
    
    def plot_confusion_matrix(self, y_true, y_pred, output_name: str = "confusion_matrix"):
        """
        Plot confusion matrix.
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            output_name: Name for output file
        """
        cm = confusion_matrix(y_true, y_pred)
        
        fig, ax = plt.subplots(figsize=(10, 10))
        
        # Plot heatmap
        im = ax.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
        ax.figure.colorbar(im, ax=ax)
        
        # Set ticks and labels
        ax.set(xticks=np.arange(cm.shape[1]),
               yticks=np.arange(cm.shape[0]),
               xticklabels=self.class_names,
               yticklabels=self.class_names,
               ylabel='True label',
               xlabel='Predicted label')
        
        # Rotate the tick labels
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right",
                rotation_mode="anchor")
        
        # Add text annotations
        thresh = cm.max() / 2.
        for i in range(cm.shape[0]):
            for j in range(cm.shape[1]):
                ax.text(j, i, format(cm[i, j], 'd'),
                       ha="center", va="center",
                       color="white" if cm[i, j] > thresh else "black")
        
        fig.tight_layout()
        plot_path = os.path.join(self.output_dir, 'plots', f'{output_name}.png')
        plt.savefig(plot_path, dpi=100, bbox_inches='tight')
        plt.close()
        
        print(f"Confusion matrix saved to {plot_path}")
