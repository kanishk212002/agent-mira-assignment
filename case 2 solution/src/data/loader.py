"""
Data loading module for Excel and CSV files.
"""
import pandas as pd
from pathlib import Path
from typing import Tuple, Optional
from loguru import logger

from ..config import settings


class DataLoader:
    """Load user and property data from Excel or CSV files."""
    
    def __init__(self, data_path: Optional[Path] = None):
        """
        Initialize DataLoader.
        
        Args:
            data_path: Path to data directory. Defaults to settings.raw_data_dir
        """
        self.data_path = data_path or settings.raw_data_dir
        logger.info(f"DataLoader initialized with path: {self.data_path}")
    
    def load_from_excel(self, filename: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Load user and property data from Excel file.
        
        Args:
            filename: Name of Excel file containing both sheets
            
        Returns:
            Tuple of (users_df, properties_df)
        """
        filepath = self.data_path / filename
        
        if not filepath.exists():
            raise FileNotFoundError(f"Data file not found: {filepath}")
        
        logger.info(f"Loading data from: {filepath}")
        
        try:
            # Load user data
            users_df = pd.read_excel(
                filepath, 
                sheet_name=settings.USER_DATA_SHEET
            )
            logger.info(f"Loaded {len(users_df)} users from {settings.USER_DATA_SHEET}")
            
            # Load property data
            properties_df = pd.read_excel(
                filepath, 
                sheet_name=settings.PROPERTY_DATA_SHEET
            )
            logger.info(f"Loaded {len(properties_df)} properties from {settings.PROPERTY_DATA_SHEET}")
            
            return users_df, properties_df
            
        except Exception as e:
            logger.error(f"Error loading Excel file: {e}")
            raise
    
    def load_from_csv(self, users_file: str, properties_file: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Load user and property data from separate CSV files.
        
        Args:
            users_file: Name of users CSV file
            properties_file: Name of properties CSV file
            
        Returns:
            Tuple of (users_df, properties_df)
        """
        users_path = self.data_path / users_file
        properties_path = self.data_path / properties_file
        
        logger.info(f"Loading users from: {users_path}")
        users_df = pd.read_csv(users_path)
        
        logger.info(f"Loading properties from: {properties_path}")
        properties_df = pd.read_csv(properties_path)
        
        logger.info(f"Loaded {len(users_df)} users and {len(properties_df)} properties")
        
        return users_df, properties_df
    
    def save_to_csv(self, users_df: pd.DataFrame, properties_df: pd.DataFrame, 
                    output_dir: Optional[Path] = None):
        """
        Save DataFrames to CSV files.
        
        Args:
            users_df: Users DataFrame
            properties_df: Properties DataFrame
            output_dir: Output directory. Defaults to settings.processed_data_dir
        """
        output_dir = output_dir or settings.processed_data_dir
        output_dir.mkdir(parents=True, exist_ok=True)
        
        users_path = output_dir / "users_processed.csv"
        properties_path = output_dir / "properties_processed.csv"
        
        users_df.to_csv(users_path, index=False)
        properties_df.to_csv(properties_path, index=False)
        
        logger.info(f"Saved processed data to {output_dir}")
    
    def load_processed_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Load previously processed CSV data.
        
        Returns:
            Tuple of (users_df, properties_df)
        """
        processed_dir = settings.processed_data_dir
        
        users_path = processed_dir / "users_processed.csv"
        properties_path = processed_dir / "properties_processed.csv"
        
        if not users_path.exists() or not properties_path.exists():
            raise FileNotFoundError(
                f"Processed data not found. Please run preprocessing first."
            )
        
        users_df = pd.read_csv(users_path)
        properties_df = pd.read_csv(properties_path)
        
        logger.info(f"Loaded processed data: {len(users_df)} users, {len(properties_df)} properties")
        
        return users_df, properties_df
