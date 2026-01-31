"""
Example: Train disease classifier with and without synthetic data.
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from classifier_train import ClassifierTrainer
from classifier_eval import ClassifierEvaluator
from data_loader import get_dataset
from utils.logger import get_logger

logger = get_logger(__name__)


def main():
    """Train and evaluate disease classifier."""
    
    # Configuration
    num_classes = 4
    class_names = ["healthy", "early_blight", "late_blight", "bacterial_spot"]
    batch_size = 32
    
    # Datasets
    logger.info("Loading datasets...")
    train_dataset = get_dataset(
        dataset_path="data/real",
        split="train",
        batch_size=batch_size,
        image_size=64
    )
    val_dataset = get_dataset(
        dataset_path="data/real",
        split="val",
        batch_size=batch_size,
        image_size=64
    )
    test_dataset = get_dataset(
        dataset_path="data/real",
        split="test",
        batch_size=batch_size,
        image_size=64
    )
    
    # Train classifier on real data only
    logger.info("\n" + "="*70)
    logger.info("TRAINING CLASSIFIER ON REAL DATA ONLY")
    logger.info("="*70)
    
    trainer = ClassifierTrainer(
        num_classes=num_classes,
        class_names=class_names,
        output_dir="classifier_outputs_real_only"
    )
    
    classifier_real, history_real, acc_real = trainer.train_classifier(
        train_dataset=train_dataset,
        val_dataset=val_dataset,
        test_dataset=test_dataset,
        epochs=50,
        model_name="classifier_real_only"
    )
    
    trainer.plot_training_history(history_real, "training_history_real")
    
    # Train classifier on augmented data (in practice, combine with synthetic images)
    logger.info("\n" + "="*70)
    logger.info("TRAINING CLASSIFIER ON AUGMENTED DATA")
    logger.info("="*70)
    logger.info("Note: In production, combine real + synthetic generated images")
    
    trainer_aug = ClassifierTrainer(
        num_classes=num_classes,
        class_names=class_names,
        output_dir="classifier_outputs_augmented"
    )
    
    # For demo, we train on the same data but with augmentation
    classifier_aug, history_aug, acc_aug = trainer_aug.train_classifier(
        train_dataset=train_dataset,
        val_dataset=val_dataset,
        test_dataset=test_dataset,
        epochs=50,
        model_name="classifier_augmented"
    )
    
    trainer_aug.plot_training_history(history_aug, "training_history_augmented")
    
    # Evaluate and compare
    logger.info("\n" + "="*70)
    logger.info("COMPARING CLASSIFIER PERFORMANCE")
    logger.info("="*70)
    
    # Get predictions on test set (for demo purposes)
    test_images = []
    test_labels = []
    
    for images, labels in test_dataset:
        test_images.extend(images.numpy())
        test_labels.extend(labels.numpy().argmax(axis=1))
    
    import numpy as np
    test_images = np.array(test_images)
    test_labels = np.array(test_labels)
    
    # Create evaluator
    evaluator = ClassifierEvaluator(
        num_classes=num_classes,
        class_names=class_names,
        output_dir="classifier_comparison"
    )
    
    # Evaluate
    results = evaluator.evaluate_models(
        classifier_real=classifier_real,
        classifier_augmented=classifier_aug,
        test_dataset=test_images,
        test_labels=test_labels
    )
    
    # Visualize comparison
    evaluator.plot_comparison("classifier_performance")
    
    # Print summary
    evaluator.print_summary()
    
    # Save results
    evaluator.save_results()
    
    logger.info("Evaluation complete!")


if __name__ == "__main__":
    main()
