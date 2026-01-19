"""
Model training module with support for multiple algorithms
Includes Random Forest, XGBoost, and LightGBM with hyperparameter tuning
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV, cross_val_score
import xgboost as xgb
import lightgbm as lgb
import joblib
from pathlib import Path
import logging
import json
from datetime import datetime
from typing import Dict, Tuple, Any
import time

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelTrainer:
    """
    Model training class supporting multiple algorithms
    Includes hyperparameter tuning and cross-validation
    """
    
    def __init__(self, config):
        """
        Initialize ModelTrainer with configuration
        
        Args:
            config: Configuration module with all settings
        """
        self.config = config
        self.models = {}
        self.best_model = None
        self.best_model_name = None
        self.training_history = {}
    
    def initialize_models(self) -> Dict[str, Any]:
        """
        Initialize all models with default parameters
        
        Returns:
            Dictionary of initialized models
        """
        logger.info("Initializing models...")
        models = {}
        
        if "random_forest" in self.config.MODELS_TO_TRAIN:
            models["random_forest"] = RandomForestRegressor(**self.config.RF_PARAMS)
            logger.info("✓ Random Forest initialized")
        
        if "xgboost" in self.config.MODELS_TO_TRAIN:
            models["xgboost"] = xgb.XGBRegressor(**self.config.XGB_PARAMS)
            logger.info("✓ XGBoost initialized")
        
        if "lightgbm" in self.config.MODELS_TO_TRAIN:
            models["lightgbm"] = lgb.LGBMRegressor(**self.config.LGBM_PARAMS)
            logger.info("✓ LightGBM initialized")
        
        self.models = models
        return models
    
    def train_model(self, model_name: str, X_train: pd.DataFrame, y_train: pd.Series,
                   X_val: pd.DataFrame = None, y_val: pd.Series = None) -> Dict:
        """
        Train a single model
        
        Args:
            model_name: Name of the model to train
            X_train: Training features
            y_train: Training target
            X_val: Validation features (optional)
            y_val: Validation target (optional)
        
        Returns:
            Dictionary with training results
        """
        logger.info(f"Training {model_name}...")
        start_time = time.time()
        
        if model_name not in self.models:
            raise ValueError(f"Model {model_name} not initialized")
        
        model = self.models[model_name]
        
        # Train the model
        if model_name == "xgboost" and X_val is not None:
            # XGBoost can use validation set during training
            model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                verbose=False
            )
        elif model_name == "lightgbm" and X_val is not None:
            # LightGBM can use validation set during training
            model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                eval_metric='rmse',
                callbacks=[lgb.early_stopping(stopping_rounds=10, verbose=False)]
            )
        else:
            # Standard training
            model.fit(X_train, y_train)
        
        training_time = time.time() - start_time
        
        logger.info(f"✓ {model_name} trained in {training_time:.2f} seconds")
        
        # Store training info
        training_info = {
            'model_name': model_name,
            'training_time': training_time,
            'n_samples': len(X_train),
            'n_features': X_train.shape[1]
        }
        
        self.training_history[model_name] = training_info
        
        return training_info
    
    def cross_validate_model(self, model_name: str, X: pd.DataFrame, y: pd.Series) -> Dict:
        """
        Perform cross-validation on a model
        
        Args:
            model_name: Name of the model
            X: Features
            y: Target
        
        Returns:
            Dictionary with CV results
        """
        logger.info(f"Cross-validating {model_name}...")
        
        if model_name not in self.models:
            raise ValueError(f"Model {model_name} not initialized")
        
        model = self.models[model_name]
        
        # Perform cross-validation
        cv_scores = cross_val_score(
            model, X, y,
            cv=self.config.CV_FOLDS,
            scoring='neg_mean_squared_error',
            n_jobs=self.config.N_JOBS
        )
        
        # Convert to RMSE
        cv_rmse = np.sqrt(-cv_scores)
        
        cv_results = {
            'cv_scores': cv_rmse.tolist(),
            'cv_mean': cv_rmse.mean(),
            'cv_std': cv_rmse.std()
        }
        
        logger.info(f"✓ CV RMSE: {cv_rmse.mean():.2f} (+/- {cv_rmse.std():.2f})")
        
        return cv_results
    
    def tune_hyperparameters(self, model_name: str, X_train: pd.DataFrame, 
                            y_train: pd.Series) -> Tuple[Any, Dict]:
        """
        Tune hyperparameters for a model
        
        Args:
            model_name: Name of the model to tune
            X_train: Training features
            y_train: Training target
        
        Returns:
            Tuple of (best_model, best_params)
        """
        logger.info(f"Tuning hyperparameters for {model_name}...")
        
        # Get base model and parameter grid
        if model_name == "random_forest":
            base_model = RandomForestRegressor(random_state=self.config.RANDOM_STATE, n_jobs=-1)
            param_grid = self.config.RF_PARAM_GRID
        elif model_name == "xgboost":
            base_model = xgb.XGBRegressor(random_state=self.config.RANDOM_STATE, n_jobs=-1)
            param_grid = self.config.XGB_PARAM_GRID
        elif model_name == "lightgbm":
            base_model = lgb.LGBMRegressor(random_state=self.config.RANDOM_STATE, n_jobs=-1)
            param_grid = self.config.LGBM_PARAM_GRID
        else:
            raise ValueError(f"Unknown model: {model_name}")
        
        # Choose search method
        if self.config.TUNING_METHOD == "grid":
            search = GridSearchCV(
                base_model,
                param_grid,
                cv=self.config.TUNING_CV_FOLDS,
                scoring='neg_mean_squared_error',
                n_jobs=self.config.N_JOBS,
                verbose=2
            )
        else:  # randomized
            search = RandomizedSearchCV(
                base_model,
                param_grid,
                n_iter=self.config.TUNING_ITERATIONS,
                cv=self.config.TUNING_CV_FOLDS,
                scoring='neg_mean_squared_error',
                n_jobs=self.config.N_JOBS,
                random_state=self.config.RANDOM_STATE,
                verbose=2
            )
        
        # Perform search
        start_time = time.time()
        search.fit(X_train, y_train)
        tuning_time = time.time() - start_time
        
        best_params = search.best_params_
        best_score = np.sqrt(-search.best_score_)
        
        logger.info(f"✓ Tuning completed in {tuning_time:.2f} seconds")
        logger.info(f"✓ Best CV RMSE: {best_score:.2f}")
        logger.info(f"✓ Best parameters: {best_params}")
        
        # Update model with best parameters
        self.models[model_name] = search.best_estimator_
        
        tuning_results = {
            'best_params': best_params,
            'best_cv_score': best_score,
            'tuning_time': tuning_time
        }
        
        return search.best_estimator_, tuning_results
    
    def train_all_models(self, X_train: pd.DataFrame, y_train: pd.Series,
                        X_val: pd.DataFrame = None, y_val: pd.Series = None,
                        tune: bool = False) -> Dict[str, Dict]:
        """
        Train all models specified in config
        
        Args:
            X_train: Training features
            y_train: Training target
            X_val: Validation features (optional)
            y_val: Validation target (optional)
            tune: Whether to tune hyperparameters
        
        Returns:
            Dictionary with all training results
        """
        logger.info("=" * 60)
        logger.info("TRAINING ALL MODELS")
        logger.info("=" * 60)
        
        # Initialize models
        self.initialize_models()
        
        all_results = {}
        
        for model_name in self.models.keys():
            logger.info(f"\n--- Training {model_name.upper()} ---")
            
            results = {}
            
            # Tune hyperparameters if requested
            if tune and self.config.PERFORM_TUNING:
                _, tuning_results = self.tune_hyperparameters(model_name, X_train, y_train)
                results['tuning'] = tuning_results
            
            # Train model
            training_info = self.train_model(model_name, X_train, y_train, X_val, y_val)
            results['training'] = training_info
            
            # Cross-validate
            cv_results = self.cross_validate_model(model_name, X_train, y_train)
            results['cross_validation'] = cv_results
            
            all_results[model_name] = results
        
        logger.info("\n" + "=" * 60)
        logger.info("ALL MODELS TRAINED")
        logger.info("=" * 60)
        
        return all_results
    
    def select_best_model(self, evaluation_results: Dict[str, Dict]) -> Tuple[str, Any]:
        """
        Select the best model based on evaluation results
        
        Args:
            evaluation_results: Dictionary with evaluation metrics for each model
        
        Returns:
            Tuple of (best_model_name, best_model)
        """
        logger.info("Selecting best model based on RMSE...")
        
        best_rmse = float('inf')
        best_name = None
        
        for model_name, metrics in evaluation_results.items():
            rmse = metrics.get('rmse', float('inf'))
            if rmse < best_rmse:
                best_rmse = rmse
                best_name = model_name
        
        self.best_model_name = best_name
        self.best_model = self.models[best_name]
        
        logger.info(f"✓ Best model: {best_name} with RMSE: {best_rmse:.2f}")
        
        return best_name, self.best_model
    
    def get_feature_importance(self, model_name: str = None, top_n: int = 20) -> pd.DataFrame:
        """
        Get feature importance from a model
        
        Args:
            model_name: Name of the model (if None, use best model)
            top_n: Number of top features to return
        
        Returns:
            DataFrame with feature importance
        """
        if model_name is None:
            model_name = self.best_model_name
            model = self.best_model
        else:
            model = self.models[model_name]
        
        if not hasattr(model, 'feature_importances_'):
            logger.warning(f"Model {model_name} does not support feature importance")
            return None
        
        # Get feature importance
        importance = model.feature_importances_
        feature_names = self.config.ALL_FEATURES if hasattr(self.config, 'ALL_FEATURES') else [f"feature_{i}" for i in range(len(importance))]
        
        # Create DataFrame
        importance_df = pd.DataFrame({
            'feature': feature_names[:len(importance)],
            'importance': importance
        })
        
        # Sort by importance
        importance_df = importance_df.sort_values('importance', ascending=False).head(top_n)
        
        logger.info(f"Top {top_n} features for {model_name}:")
        for idx, row in importance_df.iterrows():
            logger.info(f"  {row['feature']:30s} : {row['importance']:.4f}")
        
        return importance_df
    
    def save_model(self, model_name: str = None, filepath: Path = None):
        """
        Save a trained model
        
        Args:
            model_name: Name of the model to save (if None, save best model)
            filepath: Path to save the model
        """
        if model_name is None:
            model_name = self.best_model_name
            model = self.best_model
        else:
            model = self.models[model_name]
        
        if filepath is None:
            filepath = self.config.get_model_path(f"{model_name}_model.pkl")
        
        joblib.dump(model, filepath)
        logger.info(f"✓ Model {model_name} saved to {filepath}")
    
    def save_best_model(self):
        """Save the best model with metadata"""
        if self.best_model is None:
            logger.warning("No best model selected")
            return
        
        # Save model
        model_path = self.config.get_model_path(self.config.MODEL_FILENAME)
        joblib.dump(self.best_model, model_path)
        
        # Save metadata
        metadata = {
            'model_name': self.best_model_name,
            'model_type': str(type(self.best_model).__name__),
            'training_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'training_history': self.training_history.get(self.best_model_name, {}),
            'feature_names': getattr(self, 'feature_names', []),
            'config': {
                'random_state': self.config.RANDOM_STATE,
                'cv_folds': self.config.CV_FOLDS,
            }
        }
        
        metadata_path = self.config.get_model_path(self.config.METADATA_FILENAME)
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=4)
        
        logger.info(f"✓ Best model ({self.best_model_name}) and metadata saved")
    
    @staticmethod
    def load_model(filepath: Path):
        """Load a trained model"""
        model = joblib.load(filepath)
        logger.info(f"Model loaded from {filepath}")
        return model


if __name__ == "__main__":
    print("Model training module - ready for use")
