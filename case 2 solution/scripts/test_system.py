"""
Script to test the matching system with sample data.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from loguru import logger
from src.models.matcher import PropertyMatcher
from src.data.loader import DataLoader
from src.config import settings


def test_single_match():
    """Test single match calculation."""
    logger.info("\n" + "=" * 60)
    logger.info("TEST: Single Match Calculation")
    logger.info("=" * 60)
    
    matcher = PropertyMatcher(use_chromadb=True)
    
    # Load data
    loader = DataLoader(settings.processed_data_dir)
    users_df, properties_df = loader.load_processed_data()
    matcher.load_data(users_df, properties_df)
    matcher.load_existing_embeddings()
    
    # Test match between user 1 and property 1
    logger.info("\nCalculating match for User 1 and Property 1...")
    result = matcher.calculate_match(1, 1)
    
    logger.info(f"\n✓ Match Score: {result['match_score']:.2f}")
    logger.info(f"✓ Recommendation: {result['recommendation']}")
    logger.info(f"✓ Explanation: {result['explanation']}")
    
    logger.info("\nScore Breakdown:")
    for component, score in result['breakdown'].items():
        logger.info(f"  {component}: {score:.2f}")


def test_top_matches():
    """Test top matches for a user."""
    logger.info("\n" + "=" * 60)
    logger.info("TEST: Top Matches for User")
    logger.info("=" * 60)
    
    matcher = PropertyMatcher(use_chromadb=True)
    
    # Load data
    loader = DataLoader(settings.processed_data_dir)
    users_df, properties_df = loader.load_processed_data()
    matcher.load_data(users_df, properties_df)
    matcher.load_existing_embeddings()
    
    # Get top 5 matches for user 1
    logger.info("\nFinding top 5 matches for User 1...")
    matches = matcher.get_top_matches(1, top_n=5)
    
    logger.info(f"\n✓ Found {len(matches)} matches")
    logger.info("\nTop Matches:")
    for i, match in enumerate(matches, 1):
        logger.info(f"\n  #{i} - Property {match['property_id']}")
        logger.info(f"      Score: {match['match_score']:.2f}")
        logger.info(f"      Recommendation: {match['recommendation']}")


def test_custom_input():
    """Test custom input matching."""
    logger.info("\n" + "=" * 60)
    logger.info("TEST: Custom Input Matching")
    logger.info("=" * 60)
    
    matcher = PropertyMatcher(use_chromadb=True)
    
    # Load data
    loader = DataLoader(settings.processed_data_dir)
    users_df, properties_df = loader.load_processed_data()
    matcher.load_data(users_df, properties_df)
    matcher.load_existing_embeddings()
    
    # Custom input
    user_input = {
        'budget': 500000,
        'bedrooms': 3,
        'bathrooms': 2,
        'description': 'I want a modern apartment in the city with a gym and pool'
    }
    
    property_input = {
        'price': 480000,
        'bedrooms': 3,
        'bathrooms': 2,
        'living_area': 1800,
        'description': 'Modern downtown condo with fitness center, pool, and parking'
    }
    
    logger.info("\nUser Preferences:")
    logger.info(f"  Budget: ${user_input['budget']:,}")
    logger.info(f"  Bedrooms: {user_input['bedrooms']}")
    logger.info(f"  Bathrooms: {user_input['bathrooms']}")
    logger.info(f"  Description: {user_input['description']}")
    
    logger.info("\nProperty Characteristics:")
    logger.info(f"  Price: ${property_input['price']:,}")
    logger.info(f"  Bedrooms: {property_input['bedrooms']}")
    logger.info(f"  Bathrooms: {property_input['bathrooms']}")
    logger.info(f"  Living Area: {property_input['living_area']} sq ft")
    logger.info(f"  Description: {property_input['description']}")
    
    logger.info("\nCalculating match...")
    result = matcher.calculate_match_from_raw_input(user_input, property_input)
    
    logger.info(f"\n✓ Match Score: {result['match_score']:.2f}")
    logger.info(f"✓ Recommendation: {result['recommendation']}")
    logger.info(f"✓ Explanation: {result['explanation']}")


def main():
    """Run all tests."""
    logger.info("=" * 60)
    logger.info("Property Matching System - System Tests")
    logger.info("=" * 60)
    
    try:
        test_single_match()
        test_top_matches()
        test_custom_input()
        
        logger.info("\n" + "=" * 60)
        logger.info("✓ ALL TESTS PASSED!")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
