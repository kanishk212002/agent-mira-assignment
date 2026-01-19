"""
Configuration management for the Property Matching System.
"""
from pydantic_settings import BaseSettings
from pathlib import Path
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Environment
    ENV: str = "development"
    
    # Paths
    BASE_DIR: Path = Path(__file__).parent.parent
    RAW_DATA_PATH: str = "data/raw"
    PROCESSED_DATA_PATH: str = "data/processed"
    EMBEDDINGS_PATH: str = "data/embeddings"
    
    # Model Settings
    EMBEDDING_MODEL: str = "paraphrase-MiniLM-L6-v2"
    EMBEDDING_DIM: int = 384
    
    # Scoring Weights (must sum to 1.0)
    WEIGHT_BEDROOM: float = 0.15
    WEIGHT_BATHROOM: float = 0.10
    WEIGHT_BUDGET: float = 0.15
    WEIGHT_SEMANTIC: float = 0.60
    
    # API Settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    API_TITLE: str = "Property Matching API"
    API_VERSION: str = "1.0.0"
    API_DESCRIPTION: str = "AI-powered property matching system"
    
    # ChromaDB Settings
    CHROMA_PERSIST_DIRECTORY: str = "data/chromadb"
    CHROMA_COLLECTION_NAME: str = "property_matches"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
    
    # Data Files
    USER_DATA_FILE: str = "Case Study 2 Data.xlsx"
    USER_DATA_SHEET: str = "User Data"
    PROPERTY_DATA_SHEET: str = "Property Data"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
    
    @property
    def raw_data_dir(self) -> Path:
        """Get full path to raw data directory."""
        return self.BASE_DIR / self.RAW_DATA_PATH
    
    @property
    def processed_data_dir(self) -> Path:
        """Get full path to processed data directory."""
        return self.BASE_DIR / self.PROCESSED_DATA_PATH
    
    @property
    def embeddings_dir(self) -> Path:
        """Get full path to embeddings directory."""
        return self.BASE_DIR / self.EMBEDDINGS_PATH
    
    @property
    def chroma_dir(self) -> Path:
        """Get full path to ChromaDB directory."""
        return self.BASE_DIR / self.CHROMA_PERSIST_DIRECTORY
    
    def validate_weights(self) -> bool:
        """Validate that scoring weights sum to 1.0."""
        total = (
            self.WEIGHT_BEDROOM + 
            self.WEIGHT_BATHROOM + 
            self.WEIGHT_BUDGET + 
            self.WEIGHT_SEMANTIC
        )
        return abs(total - 1.0) < 0.001  # Allow small floating point error


# Global settings instance
settings = Settings()

# Validate weights on initialization
if not settings.validate_weights():
    raise ValueError(
        f"Scoring weights must sum to 1.0, got {settings.WEIGHT_BEDROOM + settings.WEIGHT_BATHROOM + settings.WEIGHT_BUDGET + settings.WEIGHT_SEMANTIC}"
    )
