"""
Data Processing Module for Civil Compliance Auditor
Handles loading and preprocessing of legal training data from Excel files
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataProcessor:
    """
    Processes legal compliance data for model training.
    Handles data from Excel files containing legal and illegal contract clauses.
    """
    
    def __init__(self, data_path):
        """
        Initialize DataProcessor with path to merged data file.
        
        Args:
            data_path (str): Path to the merged Excel file (data legal 3 merge.xlsx)
        """
        self.data_path = data_path
        self.label_encoder = LabelEncoder()
        self.df = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        
    def load_data(self):
        """
        Load data from Excel file.
        Expected columns: 'clause' or 'contract_clause', 'label' (legal/illegal)
        """
        try:
            logger.info(f"Loading data from {self.data_path}")
            self.df = pd.read_excel(self.data_path)
            logger.info(f"Data loaded successfully. Shape: {self.df.shape}")
            logger.info(f"Columns: {self.df.columns.tolist()}")
            
            # Display first few rows for verification
            logger.info(f"\nFirst 3 rows:\n{self.df.head(3)}")
            
            return self.df
            
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise
    
    def preprocess_data(self, text_column='clause', label_column='label', test_size=0.2):
        """
        Preprocess data for training.
        
        Args:
            text_column (str): Name of column containing contract clauses
            label_column (str): Name of column containing labels
            test_size (float): Proportion of data to use for testing
            
        Returns:
            tuple: (X_train, X_test, y_train, y_test)
        """
        try:
            if self.df is None:
                self.load_data()
            
            # Detect actual column names (case-insensitive and handle variations)
            text_col = None
            label_col = None
            
            for col in self.df.columns:
                col_lower = col.lower()
                # Check for clause/text columns
                if 'clause' in col_lower or 'text' in col_lower:
                    text_col = col
                # Check for label columns (including typo "lable")
                if 'label' in col_lower or 'lable' in col_lower or 'status' in col_lower or 'type' in col_lower:
                    label_col = col
            
            if text_col is None or label_col is None:
                logger.error(f"Could not auto-detect columns. Available columns: {self.df.columns.tolist()}")
                logger.error(f"Detected text_col: {text_col}, label_col: {label_col}")
                raise ValueError(f"Cannot find required columns in data. Available: {self.df.columns.tolist()}")
            
            logger.info(f"Using text column: '{text_col}', label column: '{label_col}'")
            
            # Remove rows with missing values
            self.df = self.df.dropna(subset=[text_col, label_col])
            
            # Clean text data
            self.df[text_col] = self.df[text_col].astype(str).str.strip()
            self.df[label_col] = self.df[label_col].astype(str).str.strip().str.lower()
            
            # Map labels to standard format
            # Assuming labels like: 'legal', 'illegal', 'entailment', 'violation', etc.
            label_mapping = {
                'legal': 'legal',
                'compliant': 'legal',
                'entailment': 'legal',
                'valid': 'legal',
                'illegal': 'illegal',
                'non-compliant': 'illegal',
                'violation': 'illegal',
                'unlawful': 'illegal',
                'ambiguous': 'ambiguous',
                'neutral': 'ambiguous'
            }
            
            self.df['standardized_label'] = self.df[label_col].map(
                lambda x: label_mapping.get(x, x)
            )
            
            # Display label distribution
            logger.info(f"\nLabel distribution:")
            logger.info(self.df['standardized_label'].value_counts())
            
            # Prepare features and labels
            X = self.df[text_col].values
            y = self.df['standardized_label'].values
            
            # Encode labels
            y_encoded = self.label_encoder.fit_transform(y)
            logger.info(f"\nLabel encoding: {dict(zip(self.label_encoder.classes_, range(len(self.label_encoder.classes_))))}")
            
            # Split data
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                X, y_encoded, test_size=test_size, random_state=42, stratify=y_encoded
            )
            
            logger.info(f"\nData split complete:")
            logger.info(f"Training samples: {len(self.X_train)}")
            logger.info(f"Testing samples: {len(self.X_test)}")
            
            return self.X_train, self.X_test, self.y_train, self.y_test
            
        except Exception as e:
            logger.error(f"Error preprocessing data: {str(e)}")
            raise
    
    def get_label_names(self):
        """Get the original label names."""
        return self.label_encoder.classes_
    
    def save_processed_data(self, output_dir):
        """
        Save processed data to CSV files.
        
        Args:
            output_dir (str): Directory to save processed data
        """
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            # Save train data
            train_df = pd.DataFrame({
                'text': self.X_train,
                'label': self.y_train
            })
            train_df.to_csv(os.path.join(output_dir, 'train_data.csv'), index=False)
            
            # Save test data
            test_df = pd.DataFrame({
                'text': self.X_test,
                'label': self.y_test
            })
            test_df.to_csv(os.path.join(output_dir, 'test_data.csv'), index=False)
            
            # Save label encoder classes
            label_df = pd.DataFrame({
                'label_id': range(len(self.label_encoder.classes_)),
                'label_name': self.label_encoder.classes_
            })
            label_df.to_csv(os.path.join(output_dir, 'label_mapping.csv'), index=False)
            
            logger.info(f"Processed data saved to {output_dir}")
            
        except Exception as e:
            logger.error(f"Error saving processed data: {str(e)}")
            raise


if __name__ == "__main__":
    # Example usage
    data_path = "../data legal 3 merge.xlsx"
    processor = DataProcessor(data_path)
    
    # Load and preprocess data
    X_train, X_test, y_train, y_test = processor.preprocess_data()
    
    # Save processed data
    processor.save_processed_data("../data/processed")
    
    print("\nData processing complete!")
    print(f"Label names: {processor.get_label_names()}")
