"""
FastAPI Backend for Earthquake Prediction

This module provides a REST API for earthquake prediction:
- POST /predict: Predict magnitude and probability for a given location
"""

import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import numpy as np

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from tensorflow import keras
from data.fetch_data import fetch_data_for_location
from training.preprocess import (
    prepare_inference_data,
    load_scaler,
    SEQUENCE_LENGTH,
)


# =========================================
# Configuration
# =========================================
MODELS_DIR = os.path.join(PROJECT_ROOT, "models")
REGRESSION_MODEL_PATH = os.path.join(MODELS_DIR, "lstm_magnitude.keras")
CLASSIFICATION_MODEL_PATH = os.path.join(MODELS_DIR, "lstm_probability.keras")
SCALER_PATH = os.path.join(MODELS_DIR, "scaler.save")

# Constants
DISCLAIMER = "AI-Based Seismic Risk Assessment. Analyzed from recent geological data patterns."


# =========================================
# Global Model Loading
# =========================================
# Models are loaded once at startup for efficiency
regression_model = None
classification_model = None
scaler = None


def load_models():
    """Load models and scaler."""
    global regression_model, classification_model, scaler
    
    print("Loading models...")
    
    # Check if models exist
    if not os.path.exists(REGRESSION_MODEL_PATH):
        print(f"Warning: Regression model not found at {REGRESSION_MODEL_PATH}")
        print("Please run 'python run_training.py' first to train the models.")
    else:
        regression_model = keras.models.load_model(REGRESSION_MODEL_PATH)
        print(f"  Loaded regression model: {REGRESSION_MODEL_PATH}")
    
    if not os.path.exists(CLASSIFICATION_MODEL_PATH):
        print(f"Warning: Classification model not found at {CLASSIFICATION_MODEL_PATH}")
    else:
        classification_model = keras.models.load_model(CLASSIFICATION_MODEL_PATH)
        print(f"  Loaded classification model: {CLASSIFICATION_MODEL_PATH}")
    
    if not os.path.exists(SCALER_PATH):
        print(f"Warning: Scaler not found at {SCALER_PATH}")
    else:
        scaler = load_scaler(SCALER_PATH)
        print(f"  Loaded scaler: {SCALER_PATH}")
    
    print("Model loading complete!")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown."""
    # Startup
    load_models()
    yield
    # Shutdown (nothing to clean up)


# =========================================
# FastAPI App Setup
# =========================================
app = FastAPI(
    title="Earthquake Prediction API",
    description="Predict earthquake magnitude and probability using LSTM models",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================
# Request/Response Models
# =========================================
class PredictionRequest(BaseModel):
    """Request body for prediction endpoint."""
    latitude: float = Field(..., ge=-90, le=90, description="Latitude of the location")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude of the location")


class PredictionResponse(BaseModel):
    """Response body for prediction endpoint."""
    region: str = Field(..., description="Region description")
    predicted_magnitude: float = Field(..., description="Predicted next-day maximum magnitude")
    probability_magnitude_4_5_plus: float = Field(..., description="Probability of magnitude >= 4.5")
    note: str = Field(..., description="Disclaimer note")
    data_points_used: Optional[int] = Field(None, description="Number of earthquake data points used")


# =========================================
# Endpoints
# =========================================
@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "online",
        "service": "Earthquake Prediction API",
        "version": "1.0.0",
    }


@app.get("/health")
async def health_check():
    """Detailed health check with model status."""
    return {
        "status": "online",
        "models_loaded": {
            "regression": regression_model is not None,
            "classification": classification_model is not None,
            "scaler": scaler is not None,
        },
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """
    Predict earthquake magnitude and probability for a given location.
    
    The endpoint:
    1. Fetches last 30 days of earthquakes within ±2° of the given location
    2. Preprocesses data the same way as training
    3. Runs both LSTM models
    4. Returns predictions with disclaimer
    """
    # Check if models are loaded
    if regression_model is None or classification_model is None or scaler is None:
        raise HTTPException(
            status_code=503,
            detail="Models not loaded. Please run training first with 'python run_training.py'",
        )
    
    lat = request.latitude
    lon = request.longitude
    
    # Fetch earthquake data for the region
    print(f"Fetching data for lat={lat}, lon={lon}...")
    df = fetch_data_for_location(
        latitude=lat,
        longitude=lon,
        days=SEQUENCE_LENGTH + 10,  # Fetch extra days for preprocessing
    )
    
    data_points = len(df)
    print(f"  Found {data_points} earthquakes in the region")
    
    # Handle case with no/insufficient data
    if df.empty or len(df) < 5:
        # Return default low-risk prediction with explanation
        return PredictionResponse(
            region=f"lat: {lat}, lon: {lon}",
            predicted_magnitude=0.0,
            probability_magnitude_4_5_plus=0.0,
            note=f"{DISCLAIMER} Note: Insufficient recent seismic data in this region.",
            data_points_used=data_points,
        )
    
    # Prepare data for inference
    X = prepare_inference_data(df, scaler)
    
    if X is None:
        # Insufficient days of data
        return PredictionResponse(
            region=f"lat: {lat}, lon: {lon}",
            predicted_magnitude=0.0,
            probability_magnitude_4_5_plus=0.0,
            note=f"{DISCLAIMER} Note: Need at least {SEQUENCE_LENGTH} days of data for prediction.",
            data_points_used=data_points,
        )
    
    # Run predictions
    magnitude_pred = regression_model.predict(X, verbose=0)[0][0]
    probability_pred = classification_model.predict(X, verbose=0)[0][0]
    
    # Ensure predictions are within reasonable bounds
    magnitude_pred = float(max(0.0, magnitude_pred))
    probability_pred = float(np.clip(probability_pred, 0.0, 1.0))
    
    return PredictionResponse(
        region=f"lat: {lat}, lon: {lon}",
        predicted_magnitude=round(magnitude_pred, 2),
        probability_magnitude_4_5_plus=round(probability_pred, 2),
        note=DISCLAIMER,
        data_points_used=data_points,
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
