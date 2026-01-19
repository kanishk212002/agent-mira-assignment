"""
Pydantic schemas for API request and response validation.
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict


# Request Schemas
class UserPreferenceInput(BaseModel):
    """User preference input for matching."""
    budget: float = Field(..., gt=0, description="User's budget in dollars")
    bedrooms: int = Field(..., ge=1, le=10, description="Desired number of bedrooms")
    bathrooms: int = Field(..., ge=1, le=10, description="Desired number of bathrooms")
    description: str = Field(..., min_length=10, description="Qualitative description of preferences")
    
    class Config:
        schema_extra = {
            "example": {
                "budget": 500000,
                "bedrooms": 3,
                "bathrooms": 2,
                "description": "I want a modern apartment in the city with a gym and pool"
            }
        }


class PropertyCharacteristicInput(BaseModel):
    """Property characteristic input for matching."""
    price: float = Field(..., gt=0, description="Property price in dollars")
    bedrooms: int = Field(..., ge=1, le=10, description="Number of bedrooms")
    bathrooms: int = Field(..., ge=1, le=10, description="Number of bathrooms")
    living_area: float = Field(..., gt=0, description="Living area in square feet")
    description: str = Field(..., min_length=10, description="Qualitative description of property")
    
    class Config:
        schema_extra = {
            "example": {
                "price": 480000,
                "bedrooms": 3,
                "bathrooms": 2,
                "living_area": 1800,
                "description": "Modern downtown condo with fitness center and parking"
            }
        }


class MatchRequest(BaseModel):
    """Request for single match calculation."""
    user: UserPreferenceInput
    property: PropertyCharacteristicInput


class BatchMatchRequest(BaseModel):
    """Request for batch matching."""
    user_id: int = Field(..., ge=1, description="User ID to match against all properties")
    property_ids: Optional[List[int]] = Field(None, description="Optional list of property IDs to match against")


# Response Schemas
class ScoreBreakdown(BaseModel):
    """Breakdown of individual scoring components."""
    bedroom_score: float = Field(..., ge=0, le=100)
    bathroom_score: float = Field(..., ge=0, le=100)
    budget_score: float = Field(..., ge=0, le=100)
    semantic_score: float = Field(..., ge=0, le=100)


class UserDetails(BaseModel):
    """User details in response."""
    budget: float
    bedrooms: int
    bathrooms: int
    description: str


class PropertyDetails(BaseModel):
    """Property details in response."""
    price: float
    bedrooms: int
    bathrooms: int
    living_area: float
    description: str


class MatchResponse(BaseModel):
    """Response for match calculation."""
    match_score: float = Field(..., ge=0, le=100, description="Overall match score")
    recommendation: str = Field(..., description="Match recommendation text")
    explanation: str = Field(..., description="Explanation of the match score")
    breakdown: ScoreBreakdown
    user_id: Optional[int] = None
    property_id: Optional[int] = None
    user_details: Optional[UserDetails] = None
    property_details: Optional[PropertyDetails] = None
    
    class Config:
        schema_extra = {
            "example": {
                "match_score": 87.5,
                "recommendation": "Very Good Match",
                "explanation": "Property shows perfect bedroom match, perfect bathroom match, within budget, strong semantic alignment.",
                "breakdown": {
                    "bedroom_score": 100.0,
                    "bathroom_score": 100.0,
                    "budget_score": 100.0,
                    "semantic_score": 82.3
                }
            }
        }


class SimpleMatchResult(BaseModel):
    """Simplified match result for batch responses."""
    property_id: int
    match_score: float = Field(..., ge=0, le=100)
    recommendation: str


class BatchMatchResponse(BaseModel):
    """Response for batch matching."""
    user_id: int
    total_properties: int
    matches: List[SimpleMatchResult]


class TopMatchesResponse(BaseModel):
    """Response for top matches query."""
    user_id: int
    top_n: int
    matches: List[MatchResponse]


class UserInfo(BaseModel):
    """User information."""
    user_id: int
    budget: float
    bedrooms: int
    bathrooms: int
    description: str


class PropertyInfo(BaseModel):
    """Property information."""
    property_id: int
    price: float
    bedrooms: int
    bathrooms: int
    living_area: float
    description: str


class UsersListResponse(BaseModel):
    """Response for users list."""
    total_users: int
    users: List[UserInfo]


class PropertiesListResponse(BaseModel):
    """Response for properties list."""
    total_properties: int
    properties: List[PropertyInfo]


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    model: str
    chromadb_enabled: bool


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    detail: Optional[str] = None
