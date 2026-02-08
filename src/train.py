import pandas as pd
import numpy as np
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib
import json
from datetime import datetime
from pathlib import Path
import mlflow
import mlflow.xgboost

class ModelTrainer:
    def __init__(self, experiment_name="taxi_prediction"):
        self.experiment_name = experiment_name
        mlflow.set_experiment(experiment_name)
        
    def prepare_data(self, data_path, target_column='total_amount'):
        """Load and prepare data"""
        print(f"Loading data from {data_path}...")
        df = pd.read_csv(data_path)
        
        # Separate features and target
        X = df.drop(columns=[target_column])
        y = df[target_column]
        
        print(f"Data loaded: {len(df)} rows, {len(X.columns)} features")
        return X, y
    
    def train_model(self, X, y, params=None, model_version=None):
        """Train model with MLflow tracking"""
        
        if params is None:
            params = {
                'n_estimators': 100,
                'max_depth': 6,
                'learning_rate': 0.1,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'random_state': 42
            }
        
        # Auto-generate version if not provided
        if model_version is None:
            model_version = datetime.now().strftime("v%Y%m%d_%H%M%S")
        
        print(f"\nTraining model version: {model_version}")
        print(f"Parameters: {params}")
        
        with mlflow.start_run(run_name=model_version):
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Log data info
            mlflow.log_param("train_samples", len(X_train))
            mlflow.log_param("test_samples", len(X_test))
            mlflow.log_param("num_features", X.shape[1])
            
            # Log model parameters
            mlflow.log_params(params)
            
            # Train model
            print("Training model...")
            model = XGBRegressor(**params)
            model.fit(
                X_train, y_train,
                eval_set=[(X_test, y_test)],
                verbose=False
            )
            
            # Evaluate
            print("Evaluating model...")
            y_pred_train = model.predict(X_train)
            y_pred_test = model.predict(X_test)
            
            # Calculate metrics
            metrics = {
                'train_rmse': np.sqrt(mean_squared_error(y_train, y_pred_train)),
                'test_rmse': np.sqrt(mean_squared_error(y_test, y_pred_test)),
                'train_mae': mean_absolute_error(y_train, y_pred_train),
                'test_mae': mean_absolute_error(y_test, y_pred_test),
                'train_r2': r2_score(y_train, y_pred_train),
                'test_r2': r2_score(y_test, y_pred_test)
            }
            
            # Log metrics
            for metric_name, metric_value in metrics.items():
                mlflow.log_metric(metric_name, metric_value)
            
            print(f"\nModel Performance:")
            print(f"  Train RMSE: {metrics['train_rmse']:.4f}")
            print(f"  Test RMSE:  {metrics['test_rmse']:.4f}")
            print(f"  Test R²:    {metrics['test_r2']:.4f}")
            
            # Save model artifacts
            self.save_model(
                model=model,
                feature_names=X.columns.tolist(),
                metrics=metrics,
                params=params,
                version=model_version
            )
            
            # Log model to MLflow
            mlflow.xgboost.log_model(model, "model")
            
            # Register model
            model_uri = f"runs:/{mlflow.active_run().info.run_id}/model"
            mlflow.register_model(model_uri, "taxi_prediction_model")
            
            print(f"\n✓ Model {model_version} trained and saved successfully!")
            
            return model, metrics
    
    def save_model(self, model, feature_names, metrics, params, version):
        """Save model and metadata to disk"""
        models_dir = Path('models')
        models_dir.mkdir(exist_ok=True)
        
        # Save with version in filename
        model_filename = f'xgboost_model_{version}.joblib'
        model_path = models_dir / model_filename
        joblib.dump(model, model_path)
        print(f"Model saved to: {model_path}")
        
        # Save feature names
        feature_path = models_dir / f'feature_names_{version}.json'
        with open(feature_path, 'w') as f:
            json.dump(feature_names, f, indent=2)
        
        # Save metadata
        metadata = {
            'version': version,
            'model_type': 'XGBoost',
            'trained_date': datetime.now().isoformat(),
            'features': feature_names,
            'num_features': len(feature_names),
            'parameters': params,
            'metrics': metrics
        }
        
        metadata_path = models_dir / f'metadata_{version}.json'
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        # Create version registry
        self.update_version_registry(version, metrics, model_filename)
        
        return model_path
    
    def update_version_registry(self, version, metrics, model_filename):
        """Maintain a registry of all model versions"""
        registry_path = Path('../models/model_registry.json')
        
        # Load existing registry or create new
        if registry_path.exists():
            with open(registry_path, 'r') as f:
                registry = json.load(f)
        else:
            registry = {'models': []}
        
        # Add new model
        registry['models'].append({
            'version': version,
            'filename': model_filename,
            'trained_date': datetime.now().isoformat(),
            'metrics': metrics,
            'status': 'trained'  # Can be: trained, staging, production, archived
        })
        
        # Save registry
        with open(registry_path, 'w') as f:
            json.dump(registry, indent=2, fp=f)
        
        print(f"Registry updated: {registry_path}")
    
    def compare_models(self, version1, version2):
        """Compare two model versions"""
        registry_path = Path('../models/model_registry.json')
        
        if not registry_path.exists():
            print("No model registry found")
            return
        
        with open(registry_path, 'r') as f:
            registry = json.load(f)
        
        model1 = next((m for m in registry['models'] if m['version'] == version1), None)
        model2 = next((m for m in registry['models'] if m['version'] == version2), None)
        
        if not model1 or not model2:
            print("One or both versions not found")
            return
        
        print(f"\n=== Model Comparison ===")
        print(f"\n{version1} vs {version2}")
        print(f"\nMetric          {version1:>15s}  {version2:>15s}  Δ")
        print("-" * 60)
        
        for metric in ['test_rmse', 'test_mae', 'test_r2']:
            val1 = model1['metrics'].get(metric, 0)
            val2 = model2['metrics'].get(metric, 0)
            delta = val2 - val1
            print(f"{metric:15s} {val1:15.4f}  {val2:15.4f}  {delta:+.4f}")

# Main execution
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Train XGBoost model')
    parser.add_argument('--data', type=str, required=True, help='Path to training data CSV')
    parser.add_argument('--target', type=str, default='total_amount', help='Target column name')
    parser.add_argument('--version', type=str, help='Model version (auto-generated if not provided)')
    parser.add_argument('--n-estimators', type=int, default=100)
    parser.add_argument('--max-depth', type=int, default=6)
    parser.add_argument('--learning-rate', type=float, default=0.1)
    
    args = parser.parse_args()
    
    # Set up parameters
    params = {
        'n_estimators': args.n_estimators,
        'max_depth': args.max_depth,
        'learning_rate': args.learning_rate,
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'random_state': 42
    }
    
    # Train model
    trainer = ModelTrainer()
    X, y = trainer.prepare_data(args.data, args.target)
    model, metrics = trainer.train_model(X, y, params, args.version)