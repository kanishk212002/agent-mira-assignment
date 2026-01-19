"""
Script to generate embeddings for users and properties.
Run this script after preprocessing data.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from loguru import logger
from src.data.loader import DataLoader
from src.data.preprocessor import DataPreprocessor
from src.models.embeddings import EmbeddingGenerator
from src.config import settings

def main():
    """Main function to generate embeddings."""
    
    logger.info("=" * 60)
    logger.info("Property Matching System - Embedding Generation")
    logger.info("=" * 60)
    
    # Step 1: Load raw data
    logger.info("\n[Step 1/4] Loading raw data...")
    loader = DataLoader(settings.raw_data_dir)
    
    try:
        users_df, properties_df = loader.load_from_excel(settings.USER_DATA_FILE)
        logger.info(f"✓ Loaded {len(users_df)} users and {len(properties_df)} properties")
    except FileNotFoundError:
        logger.error(f"Data file not found: {settings.USER_DATA_FILE}")
        logger.error(f"Please place the Excel file in: {settings.raw_data_dir}")
        return
    
    # Step 2: Preprocess data
    logger.info("\n[Step 2/4] Preprocessing data...")
    preprocessor = DataPreprocessor()
    
    users_processed = preprocessor.preprocess_users(users_df)
    properties_processed = preprocessor.preprocess_properties(properties_df)
    
    logger.info("✓ Data preprocessing complete")
    
    # Display statistics
    user_stats = preprocessor.get_data_statistics(users_processed, "Users")
    property_stats = preprocessor.get_data_statistics(properties_processed, "Properties")
    
    logger.info(f"\nUser Statistics:")
    logger.info(f"  Total Users: {user_stats['rows']}")
    logger.info(f"  Budget Range: ${user_stats['price_stats']['min']:,.0f} - ${user_stats['price_stats']['max']:,.0f}")
    logger.info(f"  Median Budget: ${user_stats['price_stats']['median']:,.0f}")
    
    logger.info(f"\nProperty Statistics:")
    logger.info(f"  Total Properties: {property_stats['rows']}")
    logger.info(f"  Price Range: ${property_stats['price_stats']['min']:,.0f} - ${property_stats['price_stats']['max']:,.0f}")
    logger.info(f"  Median Price: ${property_stats['price_stats']['median']:,.0f}")
    
    # Step 3: Save processed data
    logger.info("\n[Step 3/4] Saving processed data...")
    loader.save_to_csv(users_processed, properties_processed)
    logger.info(f"✓ Saved to: {settings.processed_data_dir}")
    
    # Step 4: Generate embeddings
    logger.info("\n[Step 4/4] Generating embeddings...")
    logger.info(f"Using model: {settings.EMBEDDING_MODEL}")
    
    embedding_gen = EmbeddingGenerator(use_chromadb=True)
    
    # Generate user embeddings
    logger.info("\nGenerating user embeddings...")
    user_embeddings = embedding_gen.store_user_embeddings(users_processed)
    logger.info(f"✓ User embeddings shape: {user_embeddings.shape}")
    
    # Generate property embeddings
    logger.info("\nGenerating property embeddings...")
    property_embeddings = embedding_gen.store_property_embeddings(properties_processed)
    logger.info(f"✓ Property embeddings shape: {property_embeddings.shape}")
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("✓ EMBEDDING GENERATION COMPLETE!")
    logger.info("=" * 60)
    logger.info(f"\nGenerated embeddings for:")
    logger.info(f"  - {len(users_processed)} users")
    logger.info(f"  - {len(properties_processed)} properties")
    logger.info(f"\nData saved to:")
    logger.info(f"  - Processed CSV: {settings.processed_data_dir}")
    logger.info(f"  - Embeddings: {settings.embeddings_dir}")
    logger.info(f"  - ChromaDB: {settings.chroma_dir}")
    logger.info(f"\nYou can now:")
    logger.info(f"  - Start the API: uvicorn src.api.app:app --reload")
    logger.info(f"  - Start the UI: streamlit run ui/app.py")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
