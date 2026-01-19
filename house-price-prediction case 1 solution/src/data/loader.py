"""
Data loading utilities
Handles reading data from various formats and initial validation
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Union, Tuple, List
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLoader:
    """Class to handle data loading and initial validation"""
    
    def __init__(self):
        """Initialize DataLoader"""
        self.data = None
        self.data_info = {}
    
    def load_data(self, file_path: Union[str, Path], file_type: str = None) -> pd.DataFrame:
        """
        Load data from file
        
        Args:
            file_path: Path to the data file
            file_type: Type of file ('csv', 'excel'). If None, inferred from extension
        
        Returns:
            DataFrame with loaded data
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Infer file type from extension if not provided
        if file_type is None:
            file_type = file_path.suffix.lower()[1:]  # Remove the dot
        
        logger.info(f"Loading data from {file_path}")
        
        try:
            if file_type in ['csv', 'txt']:
                self.data = pd.read_csv(file_path)
            elif file_type in ['xlsx', 'xls', 'excel']:
                self.data = pd.read_excel(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            logger.info(f"Data loaded successfully. Shape: {self.data.shape}")
            self._gather_data_info()
            return self.data
        
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise
    
    def _gather_data_info(self):
        """Gather basic information about the loaded data"""
        if self.data is not None:
            self.data_info = {
                'shape': self.data.shape,
                'columns': list(self.data.columns),
                'dtypes': self.data.dtypes.to_dict(),
                'missing_values': self.data.isnull().sum().to_dict(),
                'memory_usage': self.data.memory_usage(deep=True).sum() / 1024**2  # MB
            }
    
    def get_data_info(self) -> dict:
        """Return information about the loaded data"""
        return self.data_info
    
    def validate_data(self, required_columns: List[str] = None) -> Tuple[bool, List[str]]:
        """
        Validate the loaded data
        
        Args:
            required_columns: List of columns that must be present
        
        Returns:
            Tuple of (is_valid, list_of_issues)
        """
        issues = []
        
        if self.data is None:
            issues.append("No data loaded")
            return False, issues
        
        # Check if data is empty
        if len(self.data) == 0:
            issues.append("Data is empty (0 rows)")
        
        # Check required columns
        if required_columns:
            missing_cols = set(required_columns) - set(self.data.columns)
            if missing_cols:
                issues.append(f"Missing required columns: {missing_cols}")
        
        # Check for completely empty columns
        empty_cols = [col for col in self.data.columns if self.data[col].isnull().all()]
        if empty_cols:
            issues.append(f"Completely empty columns: {empty_cols}")
        
        # Check for duplicate rows
        n_duplicates = self.data.duplicated().sum()
        if n_duplicates > 0:
            issues.append(f"Found {n_duplicates} duplicate rows")
        
        is_valid = len(issues) == 0
        return is_valid, issues
    
    def print_summary(self):
        """Print a summary of the loaded data"""
        if self.data is None:
            print("No data loaded")
            return
        
        print("=" * 60)
        print("DATA SUMMARY")
        print("=" * 60)
        print(f"\nShape: {self.data.shape[0]} rows × {self.data.shape[1]} columns")
        print(f"\nMemory Usage: {self.data_info['memory_usage']:.2f} MB")
        
        print("\n--- Column Information ---")
        for col in self.data.columns:
            dtype = self.data[col].dtype
            missing = self.data[col].isnull().sum()
            missing_pct = (missing / len(self.data)) * 100
            print(f"{col:20s} | {str(dtype):10s} | Missing: {missing:5d} ({missing_pct:5.2f}%)")
        
        print("\n--- First Few Rows ---")
        print(self.data.head())
        
        print("\n--- Basic Statistics ---")
        print(self.data.describe())
        print("=" * 60)


def quick_load(file_path: Union[str, Path], validate: bool = True, 
               required_columns: List[str] = None) -> pd.DataFrame:
    """
    Quick function to load and optionally validate data
    
    Args:
        file_path: Path to data file
        validate: Whether to validate the data
        required_columns: List of required columns for validation
    
    Returns:
        Loaded DataFrame
    """
    loader = DataLoader()
    data = loader.load_data(file_path)
    
    if validate:
        is_valid, issues = loader.validate_data(required_columns)
        if not is_valid:
            logger.warning(f"Data validation issues found: {issues}")
            for issue in issues:
                print(f"⚠️  {issue}")
    
    return data


if __name__ == "__main__":
    # Example usage
    print("DataLoader module - Example usage:\n")
    print("loader = DataLoader()")
    print("data = loader.load_data('data/raw/your_data.csv')")
    print("loader.print_summary()")
    print("is_valid, issues = loader.validate_data(['Property ID', 'Price'])")
