"""
Configuration file for House Price Prediction project
Contains all parameters, paths, and settings
"""
import os
from pathlib import Path
import multiprocessing

# ==================== PROJECT PATHS ====================
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
SPLITS_DATA_DIR = DATA_DIR / "splits"
MODELS_DIR = BASE_DIR / "models"
NOTEBOOKS_DIR = BASE_DIR / "notebooks"

# Create directories if they don't exist
for directory in [RAW_DATA_DIR, PROCESSED_DATA_DIR, SPLITS_DATA_DIR, MODELS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# ==================== DATA SETTINGS ====================
# Column names
TARGET_COLUMN = "Price"
ID_COLUMN = "Property ID"
DATE_COLUMN = "Date Sold"

# Feature columns
NUMERICAL_FEATURES = ["Size", "Bedrooms", "Bathrooms", "Year Built"]
CATEGORICAL_FEATURES = ["Location", "Condition", "Type"]
DATE_FEATURES = [DATE_COLUMN]

# All features (excluding target and ID)
ALL_FEATURES = NUMERICAL_FEATURES + CATEGORICAL_FEATURES + DATE_FEATURES

# ==================== PREPROCESSING SETTINGS ====================
# Missing value strategy
MISSING_VALUE_STRATEGY = {
    "Year Built": "median",  # Can be 'median', 'mean', 'mode', or specific value
    "Bedrooms": "median",
    "Bathrooms": "median",
    "Size": "median",
    "Condition": "mode",
    "Location": "mode",
    "Type": "mode"
}

# Outlier detection
OUTLIER_METHOD = "IQR"  # 'IQR' or 'zscore'
OUTLIER_THRESHOLD = 1.5  # For IQR method (1.5 is standard)
Z_SCORE_THRESHOLD = 3  # For z-score method

# Feature engineering
CURRENT_YEAR = 2025  # Reference year for age calculation

# Encoding strategies
CONDITION_ENCODING = {
    "Poor": 1,
    "Fair": 2,
    "Good": 3,
    "New": 4
}

# Scaling method
SCALER_TYPE = "robust"  # 'standard', 'robust', 'minmax'

# Train-test split
TEST_SIZE = 0.2
VALIDATION_SIZE = 0.1  # From training set
RANDOM_STATE = 42

# ==================== FEATURE ENGINEERING ====================
# Features to create
CREATE_AGE_FEATURE = True
CREATE_TEMPORAL_FEATURES = True  # Year, Month, Quarter from Date Sold
CREATE_INTERACTION_FEATURES = True
CREATE_RATIO_FEATURES = True

# ==================== MODEL SETTINGS ====================
# Random state for reproducibility
RANDOM_STATE = 42

# Cross-validation
CV_FOLDS = 5

# Models to train
MODELS_TO_TRAIN = ["random_forest", "xgboost", "lightgbm"]

# Random Forest parameters
RF_PARAMS = {
    "n_estimators": 200,
    "max_depth": 20,
    "min_samples_split": 5,
    "min_samples_leaf": 2,
    "max_features": "sqrt",
    "random_state": RANDOM_STATE,
    "n_jobs": -1,  # Use all CPU cores
    "verbose": 1
}

# XGBoost parameters
XGB_PARAMS = {
    "n_estimators": 200,
    "max_depth": 10,
    "learning_rate": 0.1,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "min_child_weight": 3,
    "gamma": 0,
    "reg_alpha": 0.1,
    "reg_lambda": 1,
    "random_state": RANDOM_STATE,
    "n_jobs": -1,
    "verbosity": 1
}

# LightGBM parameters
LGBM_PARAMS = {
    "n_estimators": 200,
    "max_depth": 10,
    "learning_rate": 0.1,
    "num_leaves": 31,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "min_child_samples": 20,
    "reg_alpha": 0.1,
    "reg_lambda": 1,
    "random_state": RANDOM_STATE,
    "n_jobs": -1,
    "verbose": 1
}

# Hyperparameter tuning
PERFORM_TUNING = True
TUNING_METHOD = "randomized"  # 'grid' or 'randomized'
TUNING_ITERATIONS = 50  # For randomized search
TUNING_CV_FOLDS = 3

# Random Forest tuning grid
RF_PARAM_GRID = {
    "n_estimators": [100, 200, 300],
    "max_depth": [10, 20, 30, None],
    "min_samples_split": [2, 5, 10],
    "min_samples_leaf": [1, 2, 4],
    "max_features": ["sqrt", "log2"]
}

# XGBoost tuning grid
XGB_PARAM_GRID = {
    "n_estimators": [100, 200, 300],
    "max_depth": [5, 10, 15],
    "learning_rate": [0.01, 0.05, 0.1],
    "subsample": [0.7, 0.8, 0.9],
    "colsample_bytree": [0.7, 0.8, 0.9],
    "min_child_weight": [1, 3, 5],
    "gamma": [0, 0.1, 0.2]
}

# LightGBM tuning grid
LGBM_PARAM_GRID = {
    "n_estimators": [100, 200, 300],
    "max_depth": [5, 10, 15],
    "learning_rate": [0.01, 0.05, 0.1],
    "num_leaves": [31, 50, 70],
    "subsample": [0.7, 0.8, 0.9],
    "colsample_bytree": [0.7, 0.8, 0.9],
    "min_child_samples": [10, 20, 30]
}

# ==================== EVALUATION METRICS ====================
METRICS = ["rmse", "mae", "r2", "mape"]

# ==================== MULTIPROCESSING SETTINGS ====================
# Number of CPU cores to use
N_CORES = multiprocessing.cpu_count()
N_JOBS = -1  # -1 means use all available cores

# Batch size for parallel processing
BATCH_SIZE = 1000

# ==================== API SETTINGS ====================
API_TITLE = "House Price Prediction API"
API_VERSION = "1.0.0"
API_DESCRIPTION = "API for predicting house prices using machine learning"

# Model artifacts
MODEL_FILENAME = "best_model.pkl"
PREPROCESSOR_FILENAME = "preprocessor.pkl"
METADATA_FILENAME = "model_metadata.json"

# API configuration
API_HOST = "0.0.0.0"
API_PORT = 8000
API_WORKERS = 4  # Number of worker processes

# ==================== LOGGING SETTINGS ====================
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# ==================== VISUALIZATION SETTINGS ====================
FIGURE_SIZE = (12, 6)
DPI = 100
STYLE = "seaborn-v0_8-darkgrid"

# ==================== HELPER FUNCTIONS ====================
def get_model_path(filename: str) -> Path:
    """Get full path for model file"""
    return MODELS_DIR / filename

def get_data_path(filename: str, data_type: str = "raw") -> Path:
    """Get full path for data file"""
    if data_type == "raw":
        return RAW_DATA_DIR / filename
    elif data_type == "processed":
        return PROCESSED_DATA_DIR / filename
    elif data_type == "splits":
        return SPLITS_DATA_DIR / filename
    else:
        raise ValueError(f"Unknown data_type: {data_type}")

# ==================== PRINT CONFIG (for debugging) ====================
if __name__ == "__main__":
    print("=" * 60)
    print("HOUSE PRICE PREDICTION - CONFIGURATION")
    print("=" * 60)
    print(f"\nBase Directory: {BASE_DIR}")
    print(f"Data Directory: {DATA_DIR}")
    print(f"Models Directory: {MODELS_DIR}")
    print(f"\nNumber of CPU Cores: {N_CORES}")
    print(f"Models to Train: {MODELS_TO_TRAIN}")
    print(f"Test Size: {TEST_SIZE}")
    print(f"Random State: {RANDOM_STATE}")
    print(f"\nNumerical Features: {NUMERICAL_FEATURES}")
    print(f"Categorical Features: {CATEGORICAL_FEATURES}")
    print(f"Target Column: {TARGET_COLUMN}")
    print("=" * 60)
