"""
Data preprocessing module for cleaning and transforming data.
"""
import pandas as pd
import numpy as np
import re
from typing import Tuple
from loguru import logger


class DataPreprocessor:
    """Preprocess user and property data for matching."""
    
    def __init__(self):
        """Initialize DataPreprocessor."""
        logger.info("DataPreprocessor initialized")
    
    def preprocess_users(self, users_df: pd.DataFrame) -> pd.DataFrame:
        """
        Preprocess user data.
        
        Args:
            users_df: Raw users DataFrame
            
        Returns:
            Processed users DataFrame
        """
        df = users_df.copy()
        
        logger.info("Preprocessing user data...")
        
        # Rename columns to standardized format
        column_mapping = {
            'User ID': 'user_id',
            'Budget': 'budget',
            'Bedrooms': 'bedrooms',
            'Bathrooms': 'bathrooms',
            'Qualitative Description': 'description'
        }
        df.rename(columns=column_mapping, inplace=True)
        
        # Parse budget strings ($500k -> 500000)
        df['budget'] = df['budget'].apply(self._parse_currency)
        
        # Ensure numerical columns are correct type
        df['bedrooms'] = df['bedrooms'].astype(int)
        df['bathrooms'] = df['bathrooms'].astype(int)
        
        # Clean description text
        df['description'] = df['description'].apply(self._clean_text)
        
        # Handle missing values
        df = self._handle_missing_values(df, 'user')
        
        logger.info(f"User data preprocessed: {len(df)} records")
        
        return df
    
    def preprocess_properties(self, properties_df: pd.DataFrame) -> pd.DataFrame:
        """
        Preprocess property data.
        
        Args:
            properties_df: Raw properties DataFrame
            
        Returns:
            Processed properties DataFrame
        """
        df = properties_df.copy()
        
        logger.info("Preprocessing property data...")
        
        # Rename columns to standardized format
        column_mapping = {
            'Property ID': 'property_id',
            'Price': 'price',
            'Bedrooms': 'bedrooms',
            'Bathrooms': 'bathrooms',
            'Living Area (sq ft)': 'living_area',
            'Qualitative Description': 'description'
        }
        df.rename(columns=column_mapping, inplace=True)
        
        # Parse price strings ($500k -> 500000)
        df['price'] = df['price'].apply(self._parse_currency)
        
        # Ensure numerical columns are correct type
        df['bedrooms'] = df['bedrooms'].astype(int)
        df['bathrooms'] = df['bathrooms'].astype(int)
        df['living_area'] = df['living_area'].astype(float)
        
        # Clean description text
        df['description'] = df['description'].apply(self._clean_text)
        
        # Handle missing values
        df = self._handle_missing_values(df, 'property')
        
        logger.info(f"Property data preprocessed: {len(df)} records")
        
        return df
    
    def _parse_currency(self, value: str) -> float:
        """
        Parse currency string to float.
        
        Examples:
            $500k -> 500000
            $1.2M -> 1200000
            $250,000 -> 250000
        
        Args:
            value: Currency string
            
        Returns:
            Numeric value
        """
        if pd.isna(value):
            return np.nan
        
        # Convert to string and remove whitespace
        value = str(value).strip()
        
        # Remove dollar sign and commas
        value = value.replace('$', '').replace(',', '')
        
        # Handle k (thousands) and M (millions)
        if 'k' in value.lower():
            return float(value.lower().replace('k', '')) * 1000
        elif 'm' in value.lower():
            return float(value.lower().replace('m', '')) * 1000000
        else:
            return float(value)
    
    def _clean_text(self, text: str) -> str:
        """
        Clean text description.
        
        Args:
            text: Raw text
            
        Returns:
            Cleaned text
        """
        if pd.isna(text):
            return "No description provided"
        
        # Convert to string
        text = str(text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove special characters that might cause issues
        # Keep basic punctuation for semantic understanding
        text = text.strip()
        
        return text
    
    def _handle_missing_values(self, df: pd.DataFrame, data_type: str) -> pd.DataFrame:
        """
        Handle missing values in DataFrame.
        
        Args:
            df: DataFrame to process
            data_type: 'user' or 'property'
            
        Returns:
            DataFrame with handled missing values
        """
        # Check for missing values
        missing = df.isnull().sum()
        if missing.any():
            logger.warning(f"Missing values found in {data_type} data:\n{missing[missing > 0]}")
        
        # Fill missing numerical values with median
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        for col in numerical_cols:
            if df[col].isnull().any():
                median_val = df[col].median()
                df[col].fillna(median_val, inplace=True)
                logger.info(f"Filled {col} missing values with median: {median_val}")
        
        # Fill missing text with default
        if 'description' in df.columns:
            df['description'].fillna("No description provided", inplace=True)
        
        return df
    
    def get_data_statistics(self, df: pd.DataFrame, name: str) -> dict:
        """
        Get statistics about the DataFrame.
        
        Args:
            df: DataFrame to analyze
            name: Name of the dataset
            
        Returns:
            Dictionary of statistics
        """
        stats = {
            'name': name,
            'rows': len(df),
            'columns': len(df.columns),
            'missing_values': df.isnull().sum().sum(),
            'column_names': list(df.columns)
        }
        
        # Numerical statistics
        if 'budget' in df.columns or 'price' in df.columns:
            price_col = 'budget' if 'budget' in df.columns else 'price'
            stats['price_stats'] = {
                'min': df[price_col].min(),
                'max': df[price_col].max(),
                'mean': df[price_col].mean(),
                'median': df[price_col].median()
            }
        
        if 'bedrooms' in df.columns:
            stats['bedroom_distribution'] = df['bedrooms'].value_counts().to_dict()
        
        if 'bathrooms' in df.columns:
            stats['bathroom_distribution'] = df['bathrooms'].value_counts().to_dict()
        
        return stats
