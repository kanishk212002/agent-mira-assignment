"""
FastAPI application for House Price Prediction
Provides REST API endpoints for predictions
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import sys
from pathlib import Path
import logging
from datetime import datetime
import time
from typing import Dict

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.api.schemas import (
    PropertyFeatures, PredictionResponse, BatchPredictionRequest,
    BatchPredictionResponse, HealthResponse, ModelInfoResponse, ErrorResponse
)
from src.models.predict import HousePricePredictor
from src import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=config.API_TITLE,
    version=config.API_VERSION,
    description=config.API_DESCRIPTION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global predictor instance
predictor = None


@app.on_event("startup")
async def startup_event():
    """Load model and preprocessor on startup"""
    global predictor
    
    try:
        logger.info("Loading model and preprocessor...")
        
        model_path = config.get_model_path(config.MODEL_FILENAME)
        preprocessor_path = config.get_model_path(config.PREPROCESSOR_FILENAME)
        metadata_path = config.get_model_path(config.METADATA_FILENAME)
        
        # Check if files exist
        if not model_path.exists():
            logger.error(f"Model file not found: {model_path}")
            logger.warning("API will start but predictions will fail until model is trained")
            return
        
        if not preprocessor_path.exists():
            logger.error(f"Preprocessor file not found: {preprocessor_path}")
            logger.warning("API will start but predictions will fail until preprocessor is saved")
            return
        
        predictor = HousePricePredictor(model_path, preprocessor_path, metadata_path)
        logger.info("✓ Model and preprocessor loaded successfully")
        
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        logger.warning("API will start but predictions will fail")


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint"""
    return {
        "message": "House Price Prediction API",
        "version": config.API_VERSION,
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy" if predictor is not None else "model_not_loaded",
        "model_loaded": predictor is not None,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/model_info", response_model=ModelInfoResponse, tags=["Info"])
async def get_model_info():
    """Get information about the loaded model"""
    if predictor is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model not loaded. Please train and save a model first."
        )
    
    metadata = predictor.metadata if predictor.metadata else {}
    
    return {
        "model_name": metadata.get("model_name", "unknown"),
        "model_type": metadata.get("model_type", "unknown"),
        "training_date": metadata.get("training_date", None),
        "features": metadata.get("feature_names", None),
        "version": config.API_VERSION
    }


@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict_single(property_data: PropertyFeatures):
    """
    Predict house price for a single property
    
    - **location**: City/Location of the property
    - **size**: Size in square feet
    - **bedrooms**: Number of bedrooms
    - **bathrooms**: Number of bathrooms
    - **year_built**: Year the property was built
    - **condition**: Condition (Poor, Fair, Good, New)
    - **type**: Property type
    - **date_sold**: Date sold (DD-MM-YYYY format)
    """
    if predictor is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model not loaded. Please train and save a model first."
        )
    
    try:
        # Convert to internal format (matching CSV column names)
        property_dict = {
            "Location": property_data.location,
            "Size": property_data.size,
            "Bedrooms": property_data.bedrooms,
            "Bathrooms": property_data.bathrooms,
            "Year Built": property_data.year_built,
            "Condition": property_data.condition,
            "Type": property_data.type,
            "Date Sold": property_data.date_sold
        }
        
        # Make prediction
        result = predictor.predict_single(property_dict)
        
        return result
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


@app.post("/predict_batch", response_model=BatchPredictionResponse, tags=["Prediction"])
async def predict_batch(request: BatchPredictionRequest):
    """
    Predict house prices for multiple properties (with multiprocessing support)
    
    Accepts a list of properties and returns predictions for all of them.
    Can use multiprocessing for faster predictions on large batches.
    """
    if predictor is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model not loaded. Please train and save a model first."
        )
    
    try:
        start_time = time.time()
        
        # Convert to internal format
        properties_list = []
        for prop in request.properties:
            property_dict = {
                "Location": prop.location,
                "Size": prop.size,
                "Bedrooms": prop.bedrooms,
                "Bathrooms": prop.bathrooms,
                "Year Built": prop.year_built,
                "Condition": prop.condition,
                "Type": prop.type,
                "Date Sold": prop.date_sold
            }
            properties_list.append(property_dict)
        
        # Make predictions
        predictions = predictor.predict_batch(
            properties_list,
            use_multiprocessing=request.use_multiprocessing
        )
        
        processing_time = time.time() - start_time
        
        return {
            "predictions": predictions,
            "total_properties": len(predictions),
            "processing_time": processing_time
        }
        
    except Exception as e:
        logger.error(f"Batch prediction error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch prediction failed: {str(e)}"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "detail": str(exc),
            "timestamp": datetime.now().isoformat()
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting API on {config.API_HOST}:{config.API_PORT}")
    uvicorn.run(
        "app:app",
        host=config.API_HOST,
        port=config.API_PORT,
        workers=config.API_WORKERS,
        reload=False
    )
