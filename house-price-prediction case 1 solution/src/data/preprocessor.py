"""
Data preprocessing pipeline with multiprocessing support
Handles cleaning, feature engineering, encoding, and scaling
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, RobustScaler, MinMaxScaler
from sklearn.model_selection import train_test_split
from typing import Tuple, Dict, List
import joblib
from pathlib import Path
import logging
from datetime import datetime
from joblib import Parallel, delayed
import multiprocessing

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HousePricePreprocessor:
    """
    Comprehensive preprocessing pipeline for house price data
    Includes cleaning, feature engineering, encoding, and scaling
    """
    
    def __init__(self, config):
        """
        Initialize preprocessor with configuration
        
        Args:
            config: Configuration module with all settings
        """
        self.config = config
        self.scaler = None
        self.feature_names = None
        self.is_fitted = False
        
        # Initialize scaler based on config
        if config.SCALER_TYPE == "standard":
            self.scaler = StandardScaler()
        elif config.SCALER_TYPE == "robust":
            self.scaler = RobustScaler()
        elif config.SCALER_TYPE == "minmax":
            self.scaler = MinMaxScaler()
        else:
            raise ValueError(f"Unknown scaler type: {config.SCALER_TYPE}")
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean the data - handle missing values, duplicates, outliers
        
        Args:
            df: Input DataFrame
        
        Returns:
            Cleaned DataFrame
        """
        logger.info("Starting data cleaning...")
        df_clean = df.copy()
        
        # 1. Remove duplicates
        initial_rows = len(df_clean)
        df_clean = df_clean.drop_duplicates()
        removed = initial_rows - len(df_clean)
        if removed > 0:
            logger.info(f"Removed {removed} duplicate rows")
        
        # 2. Handle missing values
        df_clean = self._handle_missing_values(df_clean)
        
        # 3. Remove outliers (optional, based on config)
        if hasattr(self.config, 'OUTLIER_METHOD'):
            df_clean = self._handle_outliers(df_clean)
        
        logger.info(f"Data cleaning complete. Final shape: {df_clean.shape}")
        return df_clean
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values based on configuration"""
        logger.info("Handling missing values...")
        
        for column, strategy in self.config.MISSING_VALUE_STRATEGY.items():
            if column in df.columns:
                missing_count = df[column].isnull().sum()
                if missing_count > 0:
                    if strategy == "median":
                        df[column].fillna(df[column].median(), inplace=True)
                    elif strategy == "mean":
                        df[column].fillna(df[column].mean(), inplace=True)
                    elif strategy == "mode":
                        df[column].fillna(df[column].mode()[0], inplace=True)
                    else:
                        df[column].fillna(strategy, inplace=True)
                    logger.info(f"Filled {missing_count} missing values in {column} using {strategy}")
        
        return df
    
    def _handle_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle outliers in numerical columns"""
        logger.info("Handling outliers...")
        
        numerical_cols = [col for col in self.config.NUMERICAL_FEATURES if col in df.columns]
        numerical_cols.append(self.config.TARGET_COLUMN)  # Include target
        
        if self.config.OUTLIER_METHOD == "IQR":
            for col in numerical_cols:
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - self.config.OUTLIER_THRESHOLD * IQR
                upper_bound = Q3 + self.config.OUTLIER_THRESHOLD * IQR
                
                outliers = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
                if outliers > 0:
                    # Cap outliers instead of removing
                    df[col] = df[col].clip(lower=lower_bound, upper=upper_bound)
                    logger.info(f"Capped {outliers} outliers in {col}")
        
        return df
    
    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create new features from existing ones
        
        Args:
            df: Input DataFrame
        
        Returns:
            DataFrame with engineered features
        """
        logger.info("Engineering features...")
        df_eng = df.copy()
        
        # 1. Property Age
        if self.config.CREATE_AGE_FEATURE and "Year Built" in df_eng.columns:
            df_eng["Property_Age"] = self.config.CURRENT_YEAR - df_eng["Year Built"]
            df_eng["Is_New_Property"] = (df_eng["Property_Age"] <= 5).astype(int)
            logger.info("Created Property_Age and Is_New_Property features")
        
        # 2. Temporal features from Date Sold
        if self.config.CREATE_TEMPORAL_FEATURES and self.config.DATE_COLUMN in df_eng.columns:
            df_eng[self.config.DATE_COLUMN] = pd.to_datetime(df_eng[self.config.DATE_COLUMN], 
                                                               format='%d-%m-%Y', 
                                                               errors='coerce')
            df_eng["Sale_Year"] = df_eng[self.config.DATE_COLUMN].dt.year
            df_eng["Sale_Month"] = df_eng[self.config.DATE_COLUMN].dt.month
            df_eng["Sale_Quarter"] = df_eng[self.config.DATE_COLUMN].dt.quarter
            logger.info("Created temporal features from Date Sold")
        
        # 3. Ratio features
        if self.config.CREATE_RATIO_FEATURES:
            if "Size" in df_eng.columns and "Bedrooms" in df_eng.columns:
                df_eng["Size_Per_Bedroom"] = df_eng["Size"] / (df_eng["Bedrooms"] + 1)  # +1 to avoid division by zero
            
            if "Bedrooms" in df_eng.columns and "Bathrooms" in df_eng.columns:
                df_eng["Bedroom_Bathroom_Ratio"] = df_eng["Bedrooms"] / (df_eng["Bathrooms"] + 1)
            
            if "Size" in df_eng.columns and "Bathrooms" in df_eng.columns:
                df_eng["Size_Per_Bathroom"] = df_eng["Size"] / (df_eng["Bathrooms"] + 1)
            
            logger.info("Created ratio features")
        
        # 4. Total rooms
        if "Bedrooms" in df_eng.columns and "Bathrooms" in df_eng.columns:
            df_eng["Total_Rooms"] = df_eng["Bedrooms"] + df_eng["Bathrooms"]
            logger.info("Created Total_Rooms feature")
        
        # 5. Interaction features (multiplying important features)
        if self.config.CREATE_INTERACTION_FEATURES:
            if "Size" in df_eng.columns and "Property_Age" in df_eng.columns:
                df_eng["Size_Age_Interaction"] = df_eng["Size"] * df_eng["Property_Age"]
            logger.info("Created interaction features")
        
        return df_eng
    
    def encode_features(self, df: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        """
        Encode categorical features
        
        Args:
            df: Input DataFrame
            fit: Whether to fit the encoding (True for training, False for test/new data)
        
        Returns:
            DataFrame with encoded features
        """
        logger.info("Encoding categorical features...")
        df_encoded = df.copy()
        
        # 1. Ordinal encoding for Condition
        if "Condition" in df_encoded.columns:
            df_encoded["Condition_Encoded"] = df_encoded["Condition"].map(
                self.config.CONDITION_ENCODING
            )
            # Handle any unmapped values
            df_encoded["Condition_Encoded"].fillna(
                df_encoded["Condition_Encoded"].median(), 
                inplace=True
            )
            # Drop original Condition column after encoding
            df_encoded = df_encoded.drop(columns=["Condition"])
            logger.info("Encoded Condition feature (ordinal)")
        
        # 2. One-Hot Encoding for Location and Type
        categorical_cols = [col for col in self.config.CATEGORICAL_FEATURES 
                           if col in df_encoded.columns and col != "Condition"]
        
        if categorical_cols:
            df_encoded = pd.get_dummies(df_encoded, columns=categorical_cols, 
                                       prefix=categorical_cols, drop_first=True)
            logger.info(f"One-hot encoded: {categorical_cols}")
        
        return df_encoded
    
    def prepare_features(self, df: pd.DataFrame, fit: bool = True) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare features for modeling (separate X and y, scale features)
        
        Args:
            df: Input DataFrame
            fit: Whether to fit the scaler (True for training, False for test/new data)
        
        Returns:
            Tuple of (X_scaled, y)
        """
        logger.info("Preparing features for modeling...")
        
        # Separate features and target
        if self.config.TARGET_COLUMN in df.columns:
            y = df[self.config.TARGET_COLUMN].copy()
            X = df.drop(columns=[self.config.TARGET_COLUMN], errors='ignore')
        else:
            y = None
            X = df.copy()
        
        # Drop ID and Date columns (not used for modeling)
        columns_to_drop = [self.config.ID_COLUMN, self.config.DATE_COLUMN]
        X = X.drop(columns=columns_to_drop, errors='ignore')
        
        # Ensure all columns are numeric (safety check)
        non_numeric = X.select_dtypes(include=['object']).columns.tolist()
        if non_numeric:
            logger.warning(f"Non-numeric columns found and will be dropped: {non_numeric}")
            X = X.drop(columns=non_numeric)
        
        # Store feature names before scaling
        if fit:
            self.feature_names = X.columns.tolist()
        
        # Scale numerical features
        if fit:
            X_scaled = self.scaler.fit_transform(X)
            logger.info("Fitted and transformed features")
        else:
            X_scaled = self.scaler.transform(X)
            logger.info("Transformed features using fitted scaler")
        
        # Convert back to DataFrame
        X_scaled = pd.DataFrame(X_scaled, columns=self.feature_names, index=X.index)
        
        return X_scaled, y
    
    def fit_transform(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Complete preprocessing pipeline - fit and transform (for training data)
        
        Args:
            df: Input DataFrame
        
        Returns:
            Tuple of (X_processed, y)
        """
        logger.info("Starting full preprocessing pipeline (fit_transform)...")
        
        # 1. Clean data
        df_clean = self.clean_data(df)
        
        # 2. Engineer features
        df_eng = self.engineer_features(df_clean)
        
        # 3. Encode features
        df_encoded = self.encode_features(df_eng, fit=True)
        
        # 4. Prepare features (scale and separate X, y)
        X_processed, y = self.prepare_features(df_encoded, fit=True)
        
        self.is_fitted = True
        logger.info("Preprocessing pipeline completed (fitted)")
        
        return X_processed, y
    
    def transform(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Transform new data using fitted preprocessor (for test/new data)
        
        Args:
            df: Input DataFrame
        
        Returns:
            Tuple of (X_processed, y)
        """
        if not self.is_fitted:
            raise ValueError("Preprocessor must be fitted before transform. Use fit_transform first.")
        
        logger.info("Transforming new data using fitted pipeline...")
        
        # 1. Clean data
        df_clean = self.clean_data(df)
        
        # 2. Engineer features
        df_eng = self.engineer_features(df_clean)
        
        # 3. Encode features
        df_encoded = self.encode_features(df_eng, fit=False)
        
        # Align columns with training data
        missing_cols = set(self.feature_names) - set(df_encoded.columns)
        for col in missing_cols:
            df_encoded[col] = 0
        
        # Keep only columns from training
        extra_cols = set(df_encoded.columns) - set(self.feature_names) - {self.config.TARGET_COLUMN}
        df_encoded = df_encoded.drop(columns=list(extra_cols), errors='ignore')
        
        # 4. Prepare features
        X_processed, y = self.prepare_features(df_encoded, fit=False)
        
        logger.info("Data transformation completed")
        
        return X_processed, y
    
    def save(self, filepath: Path):
        """Save the fitted preprocessor"""
        if not self.is_fitted:
            logger.warning("Saving unfitted preprocessor")
        
        joblib.dump(self, filepath)
        logger.info(f"Preprocessor saved to {filepath}")
    
    @staticmethod
    def load(filepath: Path):
        """Load a fitted preprocessor"""
        preprocessor = joblib.load(filepath)
        logger.info(f"Preprocessor loaded from {filepath}")
        return preprocessor


def parallel_preprocess(df: pd.DataFrame, config, n_jobs: int = -1) -> pd.DataFrame:
    """
    Preprocess data using parallel processing for large datasets
    
    Args:
        df: Input DataFrame
        config: Configuration object
        n_jobs: Number of parallel jobs (-1 for all cores)
    
    Returns:
        Preprocessed DataFrame
    """
    if n_jobs == -1:
        n_jobs = multiprocessing.cpu_count()
    
    logger.info(f"Parallel preprocessing with {n_jobs} cores...")
    
    # Split data into chunks
    chunks = np.array_split(df, n_jobs)
    
    # Process each chunk in parallel
    def process_chunk(chunk):
        preprocessor = HousePricePreprocessor(config)
        X, y = preprocessor.fit_transform(chunk)
        return pd.concat([X, y], axis=1)
    
    processed_chunks = Parallel(n_jobs=n_jobs)(
        delayed(process_chunk)(chunk) for chunk in chunks
    )
    
    # Combine results
    result = pd.concat(processed_chunks, ignore_index=True)
    logger.info("Parallel preprocessing completed")
    
    return result


if __name__ == "__main__":
    print("Preprocessor module - ready for use")
