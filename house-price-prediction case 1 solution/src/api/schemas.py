"""
Pydantic schemas for API request/response validation
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime


class PropertyFeatures(BaseModel):
    """Schema for property features input"""
    location: str = Field(..., description="Location/City of the property")
    size: float = Field(..., gt=0, description="Size in square feet")
    bedrooms: int = Field(..., ge=0, description="Number of bedrooms")
    bathrooms: int = Field(..., ge=0, description="Number of bathrooms")
    year_built: Optional[int] = Field(None, description="Year the property was built")
    condition: str = Field(..., description="Condition: Poor, Fair, Good, or New")
    type: str = Field(..., description="Property type")
    date_sold: Optional[str] = Field(None, description="Date sold in DD-MM-YYYY format")
    
    class Config:
        schema_extra = {
            "example": {
                "location": "CityA",
                "size": 2500,
                "bedrooms": 3,
                "bathrooms": 2,
                "year_built": 2010,
                "condition": "Good",
                "type": "Single Family",
                "date_sold": "15-01-2024"
            }
        }
    
    @validator('condition')
    def validate_condition(cls, v):
        """Validate condition values"""
        valid_conditions = ['Poor', 'Fair', 'Good', 'New']
        if v not in valid_conditions:
            raise ValueError(f"Condition must be one of: {valid_conditions}")
        return v
    
    @validator('size')
    def validate_size(cls, v):
        """Validate size is reasonable"""
        if v < 100 or v > 50000:
            raise ValueError("Size must be between 100 and 50,000 square feet")
        return v
    
    @validator('bedrooms')
    def validate_bedrooms(cls, v):
        """Validate number of bedrooms"""
        if v < 0 or v > 20:
            raise ValueError("Bedrooms must be between 0 and 20")
        return v
    
    @validator('bathrooms')
    def validate_bathrooms(cls, v):
        """Validate number of bathrooms"""
        if v < 0 or v > 20:
            raise ValueError("Bathrooms must be between 0 and 20")
        return v


class PropertyFeaturesInternal(BaseModel):
    """Internal schema matching CSV column names"""
    Location: str
    Size: float
    Bedrooms: int
    Bathrooms: int
    Year_Built: Optional[int] = Field(None, alias="Year Built")
    Condition: str
    Type: str
    Date_Sold: Optional[str] = Field(None, alias="Date Sold")
    
    class Config:
        allow_population_by_field_name = True


class PredictionResponse(BaseModel):
    """Schema for single prediction response"""
    predicted_price: float = Field(..., description="Predicted house price")
    confidence_interval: List[float] = Field(..., description="95% confidence interval [lower, upper]")
    price_per_sqft: Optional[float] = Field(None, description="Price per square foot")
    model_version: str = Field(..., description="Model version used")
    
    class Config:
        schema_extra = {
            "example": {
                "predicted_price": 525000,
                "confidence_interval": [500000, 550000],
                "price_per_sqft": 210,
                "model_version": "random_forest"
            }
        }


class BatchPredictionRequest(BaseModel):
    """Schema for batch prediction request"""
    properties: List[PropertyFeatures] = Field(..., description="List of properties")
    use_multiprocessing: bool = Field(True, description="Use multiprocessing for faster predictions")
    
    class Config:
        schema_extra = {
            "example": {
                "properties": [
                    {
                        "location": "CityA",
                        "size": 2500,
                        "bedrooms": 3,
                        "bathrooms": 2,
                        "year_built": 2010,
                        "condition": "Good",
                        "type": "Single Family",
                        "date_sold": "15-01-2024"
                    }
                ],
                "use_multiprocessing": True
            }
        }


class BatchPredictionResponse(BaseModel):
    """Schema for batch prediction response"""
    predictions: List[PredictionResponse] = Field(..., description="List of predictions")
    total_properties: int = Field(..., description="Total number of properties predicted")
    processing_time: float = Field(..., description="Processing time in seconds")


class HealthResponse(BaseModel):
    """Schema for health check response"""
    status: str = Field(..., description="API status")
    model_loaded: bool = Field(..., description="Whether model is loaded")
    timestamp: str = Field(..., description="Current timestamp")


class ModelInfoResponse(BaseModel):
    """Schema for model info response"""
    model_name: str = Field(..., description="Model name")
    model_type: str = Field(..., description="Type of model")
    training_date: Optional[str] = Field(None, description="Date model was trained")
    features: Optional[List[str]] = Field(None, description="Features used by model")
    version: str = Field(..., description="API version")


class ErrorResponse(BaseModel):
    """Schema for error responses"""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    timestamp: str = Field(..., description="Error timestamp")


if __name__ == "__main__":
    print("API schemas - ready for use")
