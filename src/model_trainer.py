"""
Model Training Module
Trains a Legal-BERT based classifier for Sri Lankan civil compliance detection
Uses NLI (Natural Language Inference) approach
"""

import os
import logging
import numpy as np
import pandas as pd
from datetime import datetime

import torch
from torch.utils.data import Dataset, DataLoader
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    EarlyStoppingCallback
)
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ComplianceDataset(Dataset):
    """Custom Dataset for contract compliance classification."""
    
    def __init__(self, texts, labels, tokenizer, max_length=512):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = str(self.texts[idx])
        label = int(self.labels[idx])
        
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': torch.tensor(label, dtype=torch.long)
        }


class ComplianceModelTrainer:
    """
    Trains a transformer-based model for legal compliance classification.
    Uses Legal-BERT or similar models fine-tuned on Sri Lankan civil law data.
    """
    
    def __init__(self, model_name='nlpaueb/legal-bert-base-uncased', num_labels=2):
        """
        Initialize trainer.
        
        Args:
            model_name (str): Hugging Face model name
            num_labels (int): Number of classification labels (2=binary, 3=three-class)
        """
        self.model_name = model_name
        self.num_labels = num_labels
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Using device: {self.device}")
        
        # Initialize tokenizer and model
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = None
        
    def prepare_datasets(self, X_train, y_train, X_test, y_test, max_length=512):
        """
        Prepare PyTorch datasets.
        
        Args:
            X_train, y_train: Training data
            X_test, y_test: Testing data
            max_length (int): Maximum sequence length
            
        Returns:
            tuple: (train_dataset, test_dataset)
        """
        train_dataset = ComplianceDataset(
            X_train, y_train, self.tokenizer, max_length
        )
        test_dataset = ComplianceDataset(
            X_test, y_test, self.tokenizer, max_length
        )
        
        logger.info(f"Train dataset size: {len(train_dataset)}")
        logger.info(f"Test dataset size: {len(test_dataset)}")
        
        return train_dataset, test_dataset
    
    def train(self, train_dataset, test_dataset, output_dir='../models/compliance_model',
              epochs=5, batch_size=8, learning_rate=2e-5):
        """
        Train the model.
        
        Args:
            train_dataset: Training dataset
            test_dataset: Testing dataset
            output_dir (str): Directory to save model
            epochs (int): Number of training epochs
            batch_size (int): Training batch size
            learning_rate (float): Learning rate
        """
        try:
            logger.info("Starting model training...")
            
            # Initialize model
            self.model = AutoModelForSequenceClassification.from_pretrained(
                self.model_name,
                num_labels=self.num_labels
            )
            self.model.to(self.device)
            
            # Define training arguments
            training_args = TrainingArguments(
                output_dir=output_dir,
                num_train_epochs=epochs,
                per_device_train_batch_size=batch_size,
                per_device_eval_batch_size=batch_size,
                learning_rate=learning_rate,
                warmup_steps=100,
                weight_decay=0.01,
                logging_dir=os.path.join(output_dir, 'logs'),
                logging_steps=10,
                eval_strategy='epoch',
                save_strategy='epoch',
                load_best_model_at_end=True,
                metric_for_best_model='accuracy',
                greater_is_better=True,
                save_total_limit=2,
                report_to='none'  # Disable wandb/tensorboard
            )
            
            # Define compute_metrics function
            def compute_metrics(eval_pred):
                predictions, labels = eval_pred
                predictions = np.argmax(predictions, axis=1)
                accuracy = accuracy_score(labels, predictions)
                return {'accuracy': accuracy}
            
            # Initialize Trainer
            trainer = Trainer(
                model=self.model,
                args=training_args,
                train_dataset=train_dataset,
                eval_dataset=test_dataset,
                compute_metrics=compute_metrics,
                callbacks=[EarlyStoppingCallback(early_stopping_patience=2)]
            )
            
            # Train model
            logger.info("Training in progress...")
            train_result = trainer.train()
            
            # Save model and tokenizer
            trainer.save_model(output_dir)
            self.tokenizer.save_pretrained(output_dir)
            
            logger.info(f"Model saved to {output_dir}")
            logger.info(f"Training complete! Metrics: {train_result.metrics}")
            
            return trainer, train_result
            
        except Exception as e:
            logger.error(f"Error during training: {str(e)}")
            raise
    
    def evaluate(self, test_dataset, label_names=None):
        """
        Evaluate the model on test data.
        
        Args:
            test_dataset: Test dataset
            label_names (list): Names of labels for reporting
            
        Returns:
            dict: Evaluation metrics
        """
        if self.model is None:
            raise ValueError("Model not trained yet!")
        
        logger.info("Evaluating model...")
        
        # Create data loader
        test_loader = DataLoader(test_dataset, batch_size=8, shuffle=False)
        
        self.model.eval()
        all_predictions = []
        all_labels = []
        
        with torch.no_grad():
            for batch in test_loader:
                input_ids = batch['input_ids'].to(self.device)
                attention_mask = batch['attention_mask'].to(self.device)
                labels = batch['labels'].to(self.device)
                
                outputs = self.model(input_ids=input_ids, attention_mask=attention_mask)
                predictions = torch.argmax(outputs.logits, dim=1)
                
                all_predictions.extend(predictions.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
        
        # Calculate metrics
        accuracy = accuracy_score(all_labels, all_predictions)
        
        if label_names is None:
            label_names = [f"Class_{i}" for i in range(self.num_labels)]
        
        report = classification_report(
            all_labels, all_predictions,
            target_names=label_names,
            output_dict=True
        )
        
        cm = confusion_matrix(all_labels, all_predictions)
        
        logger.info(f"\nAccuracy: {accuracy:.4f}")
        logger.info("\nClassification Report:")
        logger.info(classification_report(all_labels, all_predictions, target_names=label_names))
        logger.info(f"\nConfusion Matrix:\n{cm}")
        
        return {
            'accuracy': accuracy,
            'classification_report': report,
            'confusion_matrix': cm.tolist(),
            'predictions': all_predictions,
            'true_labels': all_labels
        }
    
    def save_training_info(self, output_dir, label_names, metrics):
        """
        Save training information and metadata.
        
        Args:
            output_dir (str): Directory to save info
            label_names (list): Label names
            metrics (dict): Evaluation metrics
        """
        info = {
            'model_name': self.model_name,
            'num_labels': self.num_labels,
            'label_names': label_names.tolist() if hasattr(label_names, 'tolist') else list(label_names),
            'training_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'device': str(self.device),
            'metrics': {
                'accuracy': float(metrics['accuracy']),
                'classification_report': metrics['classification_report']
            }
        }
        
        info_path = os.path.join(output_dir, 'model_info.json')
        with open(info_path, 'w') as f:
            json.dump(info, f, indent=4)
        
        logger.info(f"Training info saved to {info_path}")


def train_compliance_model(data_path, output_dir='../models/compliance_model'):
    """
    Complete training pipeline.
    
    Args:
        data_path (str): Path to merged data Excel file
        output_dir (str): Directory to save trained model
    """
    from data_processor import DataProcessor
    
    # Step 1: Load and preprocess data
    logger.info("=" * 60)
    logger.info("STEP 1: Data Loading and Preprocessing")
    logger.info("=" * 60)
    
    processor = DataProcessor(data_path)
    X_train, X_test, y_train, y_test = processor.preprocess_data()
    label_names = processor.get_label_names()
    
    # Save processed data
    processor.save_processed_data('../data/processed')
    
    # Step 2: Initialize trainer
    logger.info("\n" + "=" * 60)
    logger.info("STEP 2: Model Initialization")
    logger.info("=" * 60)
    
    num_labels = len(label_names)
    trainer = ComplianceModelTrainer(
        model_name='nlpaueb/legal-bert-base-uncased',
        num_labels=num_labels
    )
    
    # Step 3: Prepare datasets
    logger.info("\n" + "=" * 60)
    logger.info("STEP 3: Dataset Preparation")
    logger.info("=" * 60)
    
    train_dataset, test_dataset = trainer.prepare_datasets(
        X_train, y_train, X_test, y_test
    )
    
    # Step 4: Train model
    logger.info("\n" + "=" * 60)
    logger.info("STEP 4: Model Training")
    logger.info("=" * 60)
    
    trainer.train(
        train_dataset, test_dataset,
        output_dir=output_dir,
        epochs=5,
        batch_size=8,
        learning_rate=2e-5
    )
    
    # Step 5: Evaluate model
    logger.info("\n" + "=" * 60)
    logger.info("STEP 5: Model Evaluation")
    logger.info("=" * 60)
    
    metrics = trainer.evaluate(test_dataset, label_names)
    
    # Step 6: Save training info
    trainer.save_training_info(output_dir, label_names, metrics)
    
    logger.info("\n" + "=" * 60)
    logger.info("TRAINING COMPLETE!")
    logger.info("=" * 60)
    logger.info(f"Model saved to: {output_dir}")
    logger.info(f"Final Accuracy: {metrics['accuracy']:.4f}")
    
    return trainer, metrics


if __name__ == "__main__":
    # Run complete training pipeline
    data_path = "../data legal 3 merge.xlsx"
    output_dir = "../models/compliance_model"
    
    trainer, metrics = train_compliance_model(data_path, output_dir)
    
    print("\n✓ Training pipeline completed successfully!")
