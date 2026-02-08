import joblib
import json
import pandas as pd
import numpy as np
from pathlib import Path

class ModelPredictor:
    def __init__(self, model_path='../models/xgboost_model_v1.joblib'):
        """Load the model and metadata"""
        self.model = joblib.load(model_path)
        
        # Load feature names
        feature_path = Path(model_path).parent / 'feature_names.json'
        with open(feature_path, 'r') as f:
            self.feature_names = json.load(f)
        
        # Load metadata
        metadata_path = Path(model_path).parent / 'metadata.json'
        with open(metadata_path, 'r') as f:
            self.metadata = json.load(f)
    
    def validate_input(self, X):
        """Validate input data"""
        if not isinstance(X, pd.DataFrame):
            raise ValueError("Input must be a pandas DataFrame")
        
        # Check if all required features are present
        missing_features = set(self.feature_names) - set(X.columns)
        if missing_features:
            raise ValueError(f"Missing features: {missing_features}")
        
        # Ensure correct order
        X = X[self.feature_names]
        return X
    
    def predict(self, X):
        """Make predictions"""
        X_validated = self.validate_input(X)
        predictions = self.model.predict(X_validated)
        return predictions
    
    def predict_single(self, features_dict):
        """Predict for a single input as dictionary"""
        X = pd.DataFrame([features_dict])
        return self.predict(X)[0]

# Usage example
if __name__ == "__main__":
    predictor = ModelPredictor()
    
    # Example: predict on new data
    # new_data = pd.read_csv('data/new_data.csv')
    # predictions = predictor.predict(new_data)
    # print(predictions)