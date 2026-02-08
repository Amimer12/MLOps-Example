# 🚕 Taxi Trip Prediction - MLOps Project

Production-ready ML system for predicting taxi trip fares using XGBoost.

---

## 📦 Installation

```bash
# Clone repository
git clone <your-repo-url>
cd Projet_Exemplaire

# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\Activate.ps1

# Activate (Linux/Mac)
source venv/bin/activate

# Fix Windows execution policy if needed
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Install dependencies
pip install -r requirements.txt
```

---

## 🚀 Quick Start

```bash
# Test model loading
python src/predict.py

# Start API
uvicorn api.app:app --reload --host 0.0.0.0 --port 8000

# View API docs
# Open browser: http://localhost:8000/docs

# Test health check
curl http://localhost:8000/health
```

---

## 🎓 Model Training

```bash
# Train new model (basic)
python src/train.py --data data/taxi_data.csv --target total_amount

# Train with custom parameters
python src/train.py --data data/taxi_data.csv --target total_amount --n-estimators 200 --max-depth 8 --learning-rate 0.05

# Train with custom version name
python src/train.py --data data/taxi_data.csv --version v20260208_custom
```

---

## 📊 Model Management

```bash
# List all models
python src/promote_model.py list

# Promote to staging
python src/promote_model.py staging --version v20260208_143022

# Promote to production
python src/promote_model.py production --version v20260208_143022

# Rollback to previous production
python src/promote_model.py rollback

# Rollback to specific version
python src/promote_model.py rollback --version v20260207_120000
```

---

## 🔌 API Endpoints

```bash
# Health check
curl http://localhost:8000/health

# Single prediction
curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d '{...}'

# Batch prediction
curl -X POST http://localhost:8000/predict_batch -H "Content-Type: application/json" -d '[{...}, {...}]'

# Get features
curl http://localhost:8000/features

# Get model info
curl http://localhost:8000/model-info

# Interactive docs
http://localhost:8000/docs
```

---

## 🔄 Automated Retraining

```bash
# Manual retraining pipeline
python scripts/retrain_pipeline.py --data data/new_data.csv

# Auto-promote if better
python scripts/retrain_pipeline.py --data data/new_data.csv --auto-promote

# Auto-promote with minimum threshold
python scripts/retrain_pipeline.py --data data/new_data.csv --auto-promote --threshold 0.85

# Run scheduled retraining (Python)
python scripts/schedule_retraining.py
```

### Cron Schedule (Linux/Mac)

```bash
# Edit crontab
crontab -e

# Add job (every Monday at 2 AM)
0 2 * * 1 cd /path/to/project && /path/to/venv/bin/python scripts/retrain_pipeline.py --data data/latest_data.csv --auto-promote --threshold 0.85 >> logs/retrain.log 2>&1
```

### Windows Task Scheduler

1. Open Task Scheduler
2. Create Basic Task → Weekly → Monday 2:00 AM
3. Action: Start a program
   - **Program**: `C:\path\to\venv\Scripts\python.exe`
   - **Arguments**: `scripts\retrain_pipeline.py --data data\latest_data.csv --auto-promote --threshold 0.85`
   - **Start in**: `C:\path\to\Projet_Exemplaire`

---

## 🐳 Docker Commands

```bash
# Build image
docker build -t taxi-prediction-api:latest .

# Run container
docker run -p 8000:8000 taxi-prediction-api:latest

# Run with volume mount
docker run -p 8000:8000 -v $(pwd)/models:/app/models taxi-prediction-api:latest

# Docker Compose
docker-compose up -d
docker-compose logs -f api
docker-compose down

# Push to Docker Hub
docker tag taxi-prediction-api:latest username/taxi-prediction-api:latest
docker push username/taxi-prediction-api:latest
```

---

## 📈 Monitoring & Viewing

```bash
# Start MLflow UI
mlflow ui --port 5000
# View at: http://localhost:5000

# View prediction logs (real-time)
tail -f logs/predictions.log

# View last 100 predictions
tail -n 100 logs/predictions.log

# Run performance analysis
python scripts/monitor.py
```

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov=api --cov-report=html

# View coverage report
open htmlcov/index.html  # Mac/Linux
start htmlcov/index.html  # Windows

# Test specific component
pytest tests/test_predict.py -v
pytest tests/test_api.py -v
pytest tests/test_train.py -v
```

---

## 🛠️ Troubleshooting

```bash
# Check model exists
ls -la models/

# Check if port is in use (Windows)
netstat -ano | findstr :8000

# Check if port is in use (Linux/Mac)
lsof -i :8000

# Clean Docker cache
docker system prune -a

# Rebuild Docker without cache
docker build --no-cache -t taxi-prediction-api:latest .
```

---

## 📋 Quick Reference

### File Locations
- **Models**: `models/`
- **Logs**: `logs/predictions.log`
- **Model Registry**: `models/model_registry.json`
- **MLflow Experiments**: `mlruns/`

### Important URLs
- **API Docs**: http://localhost:8000/docs
- **API Health**: http://localhost:8000/health
- **MLflow UI**: http://localhost:5000

### Production Files
- `models/xgboost_model_v1.joblib` - Current production model
- `models/feature_names.json` - Feature schema
- `models/metadata.json` - Model metadata

---

## 🔑 Environment Variables

```bash
# Set in .env file or export
MODEL_VERSION=v1
LOG_LEVEL=INFO
MLFLOW_TRACKING_URI=http://localhost:5000
```

---

## 📝 Model Training Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| --data | required | Training data CSV path |
| --target | total_amount | Target column name |
| --version | auto | Model version name |
| --n-estimators | 100 | Number of trees |
| --max-depth | 6 | Max tree depth |
| --learning-rate | 0.1 | Learning rate |

---

## 🔄 Retraining Schedule Options

| Method | Command/Location |
|--------|-----------------|
| Python | `python scripts/schedule_retraining.py` |
| Cron | `crontab -e` |
| Windows | Task Scheduler GUI |
| Airflow | `dags/retrain_dag.py` |

---

## 📊 Cron Schedule Examples

```bash
# Every day at 3 AM
0 3 * * *

# Every 6 hours
0 */6 * * *

# Every Monday at 2 AM
0 2 * * 1

# First day of month
0 0 1 * *
```

---

**Version**: 1.0.0  
**Last Updated**: February 8, 2026