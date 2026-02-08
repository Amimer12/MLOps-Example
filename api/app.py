from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
import sys
from pathlib import Path
import pandas as pd

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.predict import ModelPredictor

app = FastAPI(
    title="Taxi Trip Prediction API",
    description="XGBoost model for predicting taxi trip totals",
    version="1.0.0"
)

# Load model once at startup
try:
    predictor = ModelPredictor(model_path='../models/xgboost_model_v1.joblib')
except Exception as e:
    print(f"Warning: Could not load model at startup: {e}")
    predictor = None

class PredictionInput(BaseModel):
    """Input schema for taxi trip prediction"""
    VendorID: int = Field(..., description="Vendor ID (1 or 2)")
    passenger_count: int = Field(..., ge=1, le=8, description="Number of passengers")
    trip_distance: float = Field(..., ge=0, description="Trip distance in miles")
    RatecodeID: int = Field(..., description="Rate code ID")
    store_and_fwd_flag: int = Field(..., description="Store and forward flag (0 or 1)")
    PULocationID: int = Field(..., description="Pickup location ID")
    DOLocationID: int = Field(..., description="Dropoff location ID")
    payment_type: int = Field(..., description="Payment type")
    fare_amount: float = Field(..., ge=0, description="Base fare amount")
    extra: float = Field(..., ge=0, description="Extra charges")
    mta_tax: float = Field(..., ge=0, description="MTA tax")
    tip_amount: float = Field(..., ge=0, description="Tip amount")
    tolls_amount: float = Field(..., ge=0, description="Tolls amount")
    improvement_surcharge: float = Field(..., ge=0, description="Improvement surcharge")
    congestion_surcharge: float = Field(..., ge=0, description="Congestion surcharge")
    Airport_fee: float = Field(..., ge=0, description="Airport fee")
    trip_duration_min: float = Field(..., ge=0, description="Trip duration in minutes")
    pickup_hour: int = Field(..., ge=0, le=23, description="Hour of pickup (0-23)")
    pickup_day: int = Field(..., ge=0, le=6, description="Day of week (0-6)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "VendorID": 2,
                "passenger_count": 1,
                "trip_distance": 2.5,
                "RatecodeID": 1,
                "store_and_fwd_flag": 0,
                "PULocationID": 161,
                "DOLocationID": 236,
                "payment_type": 1,
                "fare_amount": 12.5,
                "extra": 0.5,
                "mta_tax": 0.5,
                "tip_amount": 2.5,
                "tolls_amount": 0,
                "improvement_surcharge": 0.3,
                "congestion_surcharge": 2.5,
                "Airport_fee": 0,
                "trip_duration_min": 15.5,
                "pickup_hour": 14,
                "pickup_day": 3
            }
        }

class PredictionOutput(BaseModel):
    prediction: float = Field(..., description="Predicted total amount")
    model_version: str = Field(..., description="Model version used")

class BatchPredictionOutput(BaseModel):
    predictions: List[float]
    count: int
    model_version: str

@app.get("/", tags=["General"])
def read_root():
    return {
        "message": "Taxi Trip Prediction API",
        "status": "active",
        "model": "XGBoost",
        "version": "1.0.0"
    }

@app.get("/health", tags=["General"])
def health_check():
    if predictor is None:
        return {
            "status": "unhealthy",
            "model_loaded": False,
            "error": "Model not loaded"
        }
    
    return {
        "status": "healthy",
        "model_loaded": True,
        "model_metadata": predictor.metadata if hasattr(predictor, 'metadata') else {}
    }

@app.post("/predict", response_model=PredictionOutput, tags=["Prediction"])
def predict(input_data: PredictionInput):
    """
    Predict taxi trip total amount for a single trip.
    
    Returns the predicted total amount based on trip features.
    """
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        # Convert input to dictionary
        features = input_data.model_dump()
        
        # Make prediction
        prediction = predictor.predict_single(features)
        
        return {
            "prediction": float(prediction),
            "model_version": "v1"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {str(e)}")

@app.post("/predict_batch", response_model=BatchPredictionOutput, tags=["Prediction"])
def predict_batch(input_data: List[PredictionInput]):
    """
    Predict taxi trip total amounts for multiple trips.
    
    Accepts a list of trip features and returns predictions for all.
    """
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        # Convert to DataFrame
        features_list = [item.model_dump() for item in input_data]
        df = pd.DataFrame(features_list)
        
        # Make predictions
        predictions = predictor.predict(df)
        
        return {
            "predictions": predictions.tolist(),
            "count": len(predictions),
            "model_version": "v1"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Batch prediction error: {str(e)}")

@app.get("/features", tags=["Model Info"])
def get_features():
    """Return the features the model expects"""
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return {
        "features": predictor.feature_names,
        "count": len(predictor.feature_names),
        "description": "List of features required for prediction"
    }

@app.get("/model-info", tags=["Model Info"])
def get_model_info():
    """Get detailed model information"""
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return {
        "model_type": "XGBoost",
        "version": "v1",
        "metadata": predictor.metadata if hasattr(predictor, 'metadata') else {},
        "features": predictor.feature_names,
        "num_features": len(predictor.feature_names)
    }