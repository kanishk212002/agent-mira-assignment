"""
FastAPI application for Property Matching System.
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import sys
from pathlib import Path

from .schemas import (
    MatchRequest, MatchResponse, BatchMatchRequest, BatchMatchResponse,
    TopMatchesResponse, UsersListResponse, PropertiesListResponse,
    HealthResponse, ErrorResponse, SimpleMatchResult, UserInfo, PropertyInfo
)
from ..models.matcher import PropertyMatcher
from ..data.loader import DataLoader
from ..data.preprocessor import DataPreprocessor
from ..config import settings

# Configure logging
logger.remove()
logger.add(
    sys.stderr,
    format=settings.LOG_FORMAT,
    level=settings.LOG_LEVEL,
    colorize=True
)
logger.add(
    "logs/api.log",
    rotation="500 MB",
    retention="10 days",
    level=settings.LOG_LEVEL
)

# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description=settings.API_DESCRIPTION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global matcher instance
matcher: PropertyMatcher = None


@app.on_event("startup")
async def startup_event():
    """Initialize the matcher on startup."""
    global matcher
    
    logger.info("Starting Property Matching API...")
    
    try:
        # Create logs directory
        Path("logs").mkdir(exist_ok=True)
        
        # Initialize matcher
        matcher = PropertyMatcher(use_chromadb=True)
        
        # Load processed data
        loader = DataLoader(settings.processed_data_dir)
        try:
            users_df, properties_df = loader.load_processed_data()
            matcher.load_data(users_df, properties_df)
            
            # Try to load existing embeddings
            try:
                matcher.load_existing_embeddings()
                logger.info("Loaded existing embeddings")
            except FileNotFoundError:
                logger.warning("No existing embeddings found. Generating new embeddings...")
                matcher.generate_all_embeddings()
                logger.info("Embeddings generated successfully")
                
        except FileNotFoundError:
            logger.warning("Processed data not found. Please run data preprocessing first.")
            logger.info("API started but data not loaded. Use /health endpoint to check status.")
        
        logger.info("Property Matching API started successfully!")
        
    except Exception as e:
        logger.error(f"Error during startup: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down Property Matching API...")


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": "Property Matching API",
        "version": settings.API_VERSION,
        "docs": "/docs",
        "health": "/api/v1/health"
    }


@app.get("/api/v1/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy" if matcher and matcher.users_df is not None else "not_ready",
        "version": settings.API_VERSION,
        "model": settings.EMBEDDING_MODEL,
        "chromadb_enabled": matcher.use_chromadb if matcher else False
    }


@app.post("/api/v1/match", response_model=MatchResponse, tags=["Matching"])
async def calculate_match(request: MatchRequest):
    """
    Calculate match score for a single user-property pair.
    
    This endpoint accepts custom user preferences and property characteristics
    without requiring them to be in the database.
    """
    if not matcher:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Matcher not initialized"
        )
    
    try:
        logger.info("Calculating match for custom input")
        
        # Convert Pydantic models to dicts
        user_input = request.user.dict()
        property_input = request.property.dict()
        
        # Calculate match
        result = matcher.calculate_match_from_raw_input(user_input, property_input)
        
        return MatchResponse(**result)
        
    except Exception as e:
        logger.error(f"Error calculating match: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/api/v1/batch-match", response_model=BatchMatchResponse, tags=["Matching"])
async def batch_match(request: BatchMatchRequest):
    """
    Calculate match scores for a user against multiple properties.
    
    If property_ids is not provided, calculates against all properties.
    """
    if not matcher or matcher.users_df is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Data not loaded"
        )
    
    try:
        # Validate user exists
        if request.user_id not in matcher.users_df['user_id'].values:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {request.user_id} not found"
            )
        
        logger.info(f"Calculating batch matches for user {request.user_id}")
        
        # Calculate matches
        results = matcher.calculate_batch_matches(request.user_id, request.property_ids)
        
        # Format response
        simple_results = [
            SimpleMatchResult(
                property_id=r['property_id'],
                match_score=r['match_score'],
                recommendation=r['recommendation']
            )
            for r in results
        ]
        
        return BatchMatchResponse(
            user_id=request.user_id,
            total_properties=len(simple_results),
            matches=simple_results
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in batch matching: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/api/v1/top-matches/{user_id}", response_model=TopMatchesResponse, tags=["Matching"])
async def get_top_matches(user_id: int, top_n: int = 5):
    """
    Get top N property matches for a specific user.
    
    Args:
        user_id: User ID
        top_n: Number of top matches to return (default: 5)
    """
    if not matcher or matcher.users_df is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Data not loaded"
        )
    
    try:
        # Validate user exists
        if user_id not in matcher.users_df['user_id'].values:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {user_id} not found"
            )
        
        logger.info(f"Getting top {top_n} matches for user {user_id}")
        
        # Get top matches
        results = matcher.get_top_matches(user_id, top_n)
        
        # Format response
        match_responses = [MatchResponse(**r) for r in results]
        
        return TopMatchesResponse(
            user_id=user_id,
            top_n=top_n,
            matches=match_responses
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting top matches: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/api/v1/match/{user_id}/{property_id}", response_model=MatchResponse, tags=["Matching"])
async def get_specific_match(user_id: int, property_id: int):
    """
    Get match score for a specific user-property pair.
    
    Args:
        user_id: User ID
        property_id: Property ID
    """
    if not matcher or matcher.users_df is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Data not loaded"
        )
    
    try:
        # Validate user and property exist
        if user_id not in matcher.users_df['user_id'].values:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {user_id} not found"
            )
        
        if property_id not in matcher.properties_df['property_id'].values:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Property {property_id} not found"
            )
        
        logger.info(f"Getting match for user {user_id} and property {property_id}")
        
        # Calculate match
        result = matcher.calculate_match(user_id, property_id)
        
        return MatchResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting match: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/api/v1/users", response_model=UsersListResponse, tags=["Data"])
async def list_users():
    """List all users in the system."""
    if not matcher or matcher.users_df is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Data not loaded"
        )
    
    try:
        users = [
            UserInfo(
                user_id=int(row['user_id']),
                budget=float(row['budget']),
                bedrooms=int(row['bedrooms']),
                bathrooms=int(row['bathrooms']),
                description=str(row['description'])
            )
            for _, row in matcher.users_df.iterrows()
        ]
        
        return UsersListResponse(
            total_users=len(users),
            users=users
        )
        
    except Exception as e:
        logger.error(f"Error listing users: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/api/v1/users/{user_id}", response_model=UserInfo, tags=["Data"])
async def get_user(user_id: int):
    """Get details of a specific user."""
    if not matcher or matcher.users_df is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Data not loaded"
        )
    
    try:
        user_row = matcher.users_df[matcher.users_df['user_id'] == user_id]
        if user_row.empty:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {user_id} not found"
            )
        
        row = user_row.iloc[0]
        return UserInfo(
            user_id=int(row['user_id']),
            budget=float(row['budget']),
            bedrooms=int(row['bedrooms']),
            bathrooms=int(row['bathrooms']),
            description=str(row['description'])
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/api/v1/properties", response_model=PropertiesListResponse, tags=["Data"])
async def list_properties():
    """List all properties in the system."""
    if not matcher or matcher.properties_df is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Data not loaded"
        )
    
    try:
        properties = [
            PropertyInfo(
                property_id=int(row['property_id']),
                price=float(row['price']),
                bedrooms=int(row['bedrooms']),
                bathrooms=int(row['bathrooms']),
                living_area=float(row['living_area']),
                description=str(row['description'])
            )
            for _, row in matcher.properties_df.iterrows()
        ]
        
        return PropertiesListResponse(
            total_properties=len(properties),
            properties=properties
        )
        
    except Exception as e:
        logger.error(f"Error listing properties: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/api/v1/properties/{property_id}", response_model=PropertyInfo, tags=["Data"])
async def get_property(property_id: int):
    """Get details of a specific property."""
    if not matcher or matcher.properties_df is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Data not loaded"
        )
    
    try:
        property_row = matcher.properties_df[matcher.properties_df['property_id'] == property_id]
        if property_row.empty:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Property {property_id} not found"
            )
        
        row = property_row.iloc[0]
        return PropertyInfo(
            property_id=int(row['property_id']),
            price=float(row['price']),
            bedrooms=int(row['bedrooms']),
            bathrooms=int(row['bathrooms']),
            living_area=float(row['living_area']),
            description=str(row['description'])
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting property: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api.app:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
