"""
Prediction module for making predictions on new data
Supports single and batch predictions with multiprocessing
"""
import pandas as pd
import numpy as np
from pathlib import Path
import joblib
import logging
from typing import Dict, List, Union
from concurrent.futures import ProcessPoolExecutor
import json

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HousePricePredictor:
    """
    Predictor class for making predictions on new data
    """
    
    def __init__(self, model_path: Path, preprocessor_path: Path, 
                 metadata_path: Path = None):
        """
        Initialize predictor by loading model and preprocessor
        
        Args:
            model_path: Path to trained model
            preprocessor_path: Path to fitted preprocessor
            metadata_path: Path to model metadata (optional)
        """
        self.model = joblib.load(model_path)
        self.preprocessor = joblib.load(preprocessor_path)
        
        logger.info(f"Model loaded from {model_path}")
        logger.info(f"Preprocessor loaded from {preprocessor_path}")
        
        # Load metadata if available
        self.metadata = None
        if metadata_path and metadata_path.exists():
            with open(metadata_path, 'r') as f:
                self.metadata = json.load(f)
            logger.info(f"Metadata loaded from {metadata_path}")
    
    def predict_single(self, property_data: Dict) -> Dict:
        """
        Make prediction for a single property
        
        Args:
            property_data: Dictionary with property features
        
        Returns:
            Dictionary with prediction and additional info
        """
        # Convert to DataFrame
        df = pd.DataFrame([property_data])
        
        # Preprocess
        X_processed, _ = self.preprocessor.transform(df)
        
        # Predict
        prediction = self.model.predict(X_processed)[0]
        
        # Calculate confidence interval (simple approach using std of residuals)
        # In production, you might want a more sophisticated approach
        std_error = prediction * 0.1  # Assume 10% error
        confidence_interval = [
            max(0, prediction - 1.96 * std_error),  # 95% CI lower bound
            prediction + 1.96 * std_error  # 95% CI upper bound
        ]
        
        result = {
            'predicted_price': float(prediction),
            'confidence_interval': [float(x) for x in confidence_interval],
            'model_version': self.metadata.get('model_name', 'unknown') if self.metadata else 'unknown'
        }
        
        # Add price per sqft if size is available
        if 'Size' in property_data and property_data['Size'] > 0:
            result['price_per_sqft'] = float(prediction / property_data['Size'])
        
        return result
    
    def predict_batch(self, properties_data: List[Dict], use_multiprocessing: bool = True,
                     n_jobs: int = -1) -> List[Dict]:
        """
        Make predictions for multiple properties
        
        Args:
            properties_data: List of dictionaries with property features
            use_multiprocessing: Whether to use multiprocessing
            n_jobs: Number of parallel jobs (-1 for all cores)
        
        Returns:
            List of prediction dictionaries
        """
        if use_multiprocessing and len(properties_data) > 10:
            logger.info(f"Making batch predictions for {len(properties_data)} properties using multiprocessing...")
            
            # Use ProcessPoolExecutor for parallel predictions
            with ProcessPoolExecutor(max_workers=n_jobs if n_jobs > 0 else None) as executor:
                predictions = list(executor.map(self.predict_single, properties_data))
        else:
            logger.info(f"Making batch predictions for {len(properties_data)} properties...")
            predictions = [self.predict_single(prop) for prop in properties_data]
        
        logger.info(f"✓ Batch predictions completed")
        return predictions
    
    def predict_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Make predictions for a DataFrame
        
        Args:
            df: DataFrame with property features
        
        Returns:
            DataFrame with predictions added
        """
        logger.info(f"Making predictions for DataFrame with {len(df)} rows...")
        
        # Preprocess
        X_processed, _ = self.preprocessor.transform(df)
        
        # Predict
        predictions = self.model.predict(X_processed)
        
        # Add predictions to DataFrame
        df_result = df.copy()
        df_result['Predicted_Price'] = predictions
        
        # Add price per sqft if Size column exists
        if 'Size' in df_result.columns:
            df_result['Predicted_Price_Per_SqFt'] = df_result['Predicted_Price'] / df_result['Size']
        
        logger.info(f"✓ Predictions completed")
        return df_result


if __name__ == "__main__":
    print("Prediction module - ready for use")
