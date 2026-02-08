import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from src.train import ModelTrainer
from src.promote_model import ModelPromoter
import pandas as pd
from datetime import datetime

def retrain_pipeline(new_data_path, auto_promote=False, performance_threshold=None):
    """
    Complete retraining pipeline
    
    Args:
        new_data_path: Path to new training data
        auto_promote: Automatically promote if better than current production
        performance_threshold: Minimum test_r2 required for promotion
    """
    print("="*60)
    print("Starting Model Retraining Pipeline")
    print("="*60)
    
    # Step 1: Train new model
    print("\n[1/4] Training new model...")
    trainer = ModelTrainer()
    
    # Generate version name
    version = datetime.now().strftime("v%Y%m%d_%H%M%S")
    
    X, y = trainer.prepare_data(new_data_path)
    model, metrics = trainer.train_model(X, y, model_version=version)
    
    # Step 2: Compare with production model
    print("\n[2/4] Comparing with production model...")
    promoter = ModelPromoter()
    current_prod = promoter.get_production_model()
    
    if current_prod:
        print(f"\nCurrent production: {current_prod['version']}")
        print(f"  Test RMSE: {current_prod['metrics']['test_rmse']:.4f}")
        print(f"  Test R²:   {current_prod['metrics']['test_r2']:.4f}")
        
        print(f"\nNew model: {version}")
        print(f"  Test RMSE: {metrics['test_rmse']:.4f}")
        print(f"  Test R²:   {metrics['test_r2']:.4f}")
        
        # Check if new model is better
        is_better = metrics['test_r2'] > current_prod['metrics']['test_r2']
        improvement = metrics['test_r2'] - current_prod['metrics']['test_r2']
        
        print(f"\nImprovement: {improvement:+.4f}")
        
        if is_better:
            print("✓ New model performs BETTER")
        else:
            print("✗ New model performs WORSE")
    else:
        print("No production model found - first deployment")
        is_better = True
    
    # Step 3: Promote to staging
    print("\n[3/4] Promoting to staging...")
    promoter.promote_to_staging(version)
    
    # Step 4: Promote to production (if conditions met)
    print("\n[4/4] Checking production promotion criteria...")
    
    should_promote = False
    
    if auto_promote and is_better:
        if performance_threshold:
            if metrics['test_r2'] >= performance_threshold:
                should_promote = True
                print(f"✓ Meets threshold (R² >= {performance_threshold})")
            else:
                print(f"✗ Below threshold (R² < {performance_threshold})")
        else:
            should_promote = True
    
    if should_promote:
        print(f"\nPromoting {version} to PRODUCTION...")
        promoter.promote_to_production(version)
        print("\n✓ PIPELINE COMPLETE - Model deployed to production!")
    else:
        print(f"\nModel {version} kept in STAGING for manual review")
        print("To promote manually, run:")
        print(f"  python src/promote_model.py production --version {version}")
    
    print("\n" + "="*60)
    promoter.list_models()

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Automated retraining pipeline')
    parser.add_argument('--data', type=str, required=True,
                       help='Path to new training data')
    parser.add_argument('--auto-promote', action='store_true',
                       help='Automatically promote if better')
    parser.add_argument('--threshold', type=float,
                       help='Minimum R² for auto-promotion')
    
    args = parser.parse_args()
    
    retrain_pipeline(
        new_data_path=args.data,
        auto_promote=args.auto_promote,
        performance_threshold=args.threshold
    )