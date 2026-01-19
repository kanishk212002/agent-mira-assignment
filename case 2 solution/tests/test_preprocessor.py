"""
Tests for data preprocessing.
"""
import pytest
import pandas as pd
import numpy as np
from src.data.preprocessor import DataPreprocessor


@pytest.fixture
def preprocessor():
    """Create a DataPreprocessor instance."""
    return DataPreprocessor()


class TestCurrencyParsing:
    """Tests for currency string parsing."""
    
    def test_parse_thousands(self, preprocessor):
        """Test parsing thousands (k)."""
        assert preprocessor._parse_currency("$500k") == 500000
        assert preprocessor._parse_currency("$250k") == 250000
        assert preprocessor._parse_currency("$1.5k") == 1500
    
    def test_parse_millions(self, preprocessor):
        """Test parsing millions (M)."""
        assert preprocessor._parse_currency("$1M") == 1000000
        assert preprocessor._parse_currency("$2.5M") == 2500000
    
    def test_parse_plain_numbers(self, preprocessor):
        """Test parsing plain numbers."""
        assert preprocessor._parse_currency("$500000") == 500000
        assert preprocessor._parse_currency("500000") == 500000
    
    def test_parse_with_commas(self, preprocessor):
        """Test parsing numbers with commas."""
        assert preprocessor._parse_currency("$500,000") == 500000
        assert preprocessor._parse_currency("$1,200,000") == 1200000
    
    def test_parse_nan(self, preprocessor):
        """Test parsing NaN values."""
        assert np.isnan(preprocessor._parse_currency(np.nan))


class TestTextCleaning:
    """Tests for text cleaning."""
    
    def test_clean_normal_text(self, preprocessor):
        """Test cleaning normal text."""
        text = "This is a normal text."
        assert preprocessor._clean_text(text) == "This is a normal text."
    
    def test_clean_extra_whitespace(self, preprocessor):
        """Test cleaning extra whitespace."""
        text = "This  has   extra    spaces"
        assert preprocessor._clean_text(text) == "This has extra spaces"
    
    def test_clean_nan(self, preprocessor):
        """Test cleaning NaN values."""
        assert preprocessor._clean_text(np.nan) == "No description provided"
    
    def test_clean_leading_trailing_spaces(self, preprocessor):
        """Test removing leading/trailing spaces."""
        text = "  Text with spaces  "
        assert preprocessor._clean_text(text) == "Text with spaces"


class TestUserPreprocessing:
    """Tests for user data preprocessing."""
    
    def test_preprocess_users_columns(self, preprocessor):
        """Test column renaming in user preprocessing."""
        users_df = pd.DataFrame({
            'User ID': [1, 2],
            'Budget': ['$500k', '$300k'],
            'Bedrooms': [3, 2],
            'Bathrooms': [2, 1],
            'Qualitative Description': ['Test 1', 'Test 2']
        })
        
        result = preprocessor.preprocess_users(users_df)
        
        assert 'user_id' in result.columns
        assert 'budget' in result.columns
        assert 'bedrooms' in result.columns
        assert 'bathrooms' in result.columns
        assert 'description' in result.columns
    
    def test_preprocess_users_budget_parsing(self, preprocessor):
        """Test budget parsing in user preprocessing."""
        users_df = pd.DataFrame({
            'User ID': [1, 2],
            'Budget': ['$500k', '$1.2M'],
            'Bedrooms': [3, 4],
            'Bathrooms': [2, 3],
            'Qualitative Description': ['Test 1', 'Test 2']
        })
        
        result = preprocessor.preprocess_users(users_df)
        
        assert result.loc[0, 'budget'] == 500000
        assert result.loc[1, 'budget'] == 1200000


class TestPropertyPreprocessing:
    """Tests for property data preprocessing."""
    
    def test_preprocess_properties_columns(self, preprocessor):
        """Test column renaming in property preprocessing."""
        properties_df = pd.DataFrame({
            'Property ID': [1, 2],
            'Price': ['$800k', '$400k'],
            'Bedrooms': [5, 4],
            'Bathrooms': [2, 1],
            'Living Area (sq ft)': [2668, 1982],
            'Qualitative Description': ['Test 1', 'Test 2']
        })
        
        result = preprocessor.preprocess_properties(properties_df)
        
        assert 'property_id' in result.columns
        assert 'price' in result.columns
        assert 'bedrooms' in result.columns
        assert 'bathrooms' in result.columns
        assert 'living_area' in result.columns
        assert 'description' in result.columns
    
    def test_preprocess_properties_price_parsing(self, preprocessor):
        """Test price parsing in property preprocessing."""
        properties_df = pd.DataFrame({
            'Property ID': [1, 2],
            'Price': ['$800k', '$1.5M'],
            'Bedrooms': [5, 4],
            'Bathrooms': [2, 3],
            'Living Area (sq ft)': [2668, 1982],
            'Qualitative Description': ['Test 1', 'Test 2']
        })
        
        result = preprocessor.preprocess_properties(properties_df)
        
        assert result.loc[0, 'price'] == 800000
        assert result.loc[1, 'price'] == 1500000
