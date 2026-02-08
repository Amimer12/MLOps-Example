import json
import shutil
from pathlib import Path
from datetime import datetime

class ModelPromoter:
    def __init__(self):
        self.registry_path = Path('../models/model_registry.json')
        self.models_dir = Path('models')
    
    def load_registry(self):
        """Load model registry"""
        if not self.registry_path.exists():
            raise FileNotFoundError("Model registry not found")
        
        with open(self.registry_path, 'r') as f:
            return json.load(f)
    
    def save_registry(self, registry):
        """Save model registry"""
        with open(self.registry_path, 'w') as f:
            json.dump(registry, f, indent=2)
    
    def list_models(self):
        """List all models with their status"""
        registry = self.load_registry()
        
        print("\n=== Model Registry ===")
        print(f"{'Version':<20} {'Status':<15} {'Test RMSE':<12} {'Trained Date'}")
        print("-" * 70)
        
        for model in registry['models']:
            version = model['version']
            status = model['status']
            rmse = model['metrics'].get('test_rmse', 'N/A')
            date = model['trained_date'][:10]
            
            rmse_str = f"{rmse:.4f}" if isinstance(rmse, (int, float)) else rmse
            print(f"{version:<20} {status:<15} {rmse_str:<12} {date}")
    
    def promote_to_staging(self, version):
        """Promote model to staging"""
        registry = self.load_registry()
        
        # Find model
        model = next((m for m in registry['models'] if m['version'] == version), None)
        if not model:
            print(f"Model version {version} not found")
            return
        
        # Update status
        model['status'] = 'staging'
        model['promoted_to_staging'] = datetime.now().isoformat()
        
        self.save_registry(registry)
        print(f"✓ Model {version} promoted to STAGING")
    
    def promote_to_production(self, version, rollback_previous=True):
        """Promote model to production"""
        registry = self.load_registry()
        
        # Find model
        model = next((m for m in registry['models'] if m['version'] == version), None)
        if not model:
            print(f"Model version {version} not found")
            return
        
        # Archive previous production models
        if rollback_previous:
            for m in registry['models']:
                if m['status'] == 'production':
                    m['status'] = 'archived'
                    m['archived_date'] = datetime.now().isoformat()
                    print(f"Previous production model {m['version']} archived")
        
        # Update status
        model['status'] = 'production'
        model['promoted_to_production'] = datetime.now().isoformat()
        
        # Copy model files to production names (backward compatibility)
        self._copy_to_production(version)
        
        self.save_registry(registry)
        print(f"✓ Model {version} promoted to PRODUCTION")
    
    def _copy_to_production(self, version):
        """Copy versioned files to production filenames"""
        files_to_copy = [
            (f'xgboost_model_{version}.joblib', 'xgboost_model_v1.joblib'),
            (f'feature_names_{version}.json', 'feature_names.json'),
            (f'metadata_{version}.json', 'metadata.json')
        ]
        
        for src_name, dst_name in files_to_copy:
            src = self.models_dir / src_name
            dst = self.models_dir / dst_name
            
            if src.exists():
                shutil.copy2(src, dst)
                print(f"  Copied {src_name} → {dst_name}")
    
    def get_production_model(self):
        """Get current production model version"""
        registry = self.load_registry()
        prod_models = [m for m in registry['models'] if m['status'] == 'production']
        
        if not prod_models:
            print("No production model found")
            return None
        
        return prod_models[0]
    
    def rollback(self, to_version=None):
        """Rollback to previous version or specific version"""
        registry = self.load_registry()
        
        if to_version:
            # Rollback to specific version
            model = next((m for m in registry['models'] if m['version'] == to_version), None)
            if not model:
                print(f"Version {to_version} not found")
                return
            
            self.promote_to_production(to_version)
        else:
            # Rollback to last archived production model
            archived = [m for m in registry['models'] 
                       if m.get('archived_date') and 'production' in str(m.get('status', ''))]
            
            if not archived:
                print("No previous production model to rollback to")
                return
            
            # Get most recent archived
            last_archived = sorted(archived, 
                                 key=lambda x: x.get('archived_date', ''),
                                 reverse=True)[0]
            
            self.promote_to_production(last_archived['version'])

# Main execution
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Manage model promotions')
    parser.add_argument('action', choices=['list', 'staging', 'production', 'rollback'],
                       help='Action to perform')
    parser.add_argument('--version', type=str, help='Model version')
    
    args = parser.parse_args()
    
    promoter = ModelPromoter()
    
    if args.action == 'list':
        promoter.list_models()
    elif args.action == 'staging':
        if not args.version:
            print("Error: --version required for staging promotion")
        else:
            promoter.promote_to_staging(args.version)
    elif args.action == 'production':
        if not args.version:
            print("Error: --version required for production promotion")
        else:
            promoter.promote_to_production(args.version)
    elif args.action == 'rollback':
        promoter.rollback(args.version)