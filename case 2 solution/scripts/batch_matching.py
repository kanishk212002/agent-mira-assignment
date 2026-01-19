"""
Script to perform batch matching and save results.
"""
import sys
from pathlib import Path
import pandas as pd

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from loguru import logger
from src.models.matcher import PropertyMatcher
from src.data.loader import DataLoader
from src.config import settings


def main():
    """Main function for batch matching."""
    
    logger.info("=" * 60)
    logger.info("Property Matching System - Batch Matching")
    logger.info("=" * 60)
    
    # Initialize matcher
    logger.info("\n[1/3] Initializing matcher...")
    matcher = PropertyMatcher(use_chromadb=True)
    
    # Load data
    logger.info("\n[2/3] Loading data...")
    loader = DataLoader(settings.processed_data_dir)
    
    try:
        users_df, properties_df = loader.load_processed_data()
        matcher.load_data(users_df, properties_df)
        matcher.load_existing_embeddings()
        logger.info(f"✓ Loaded {len(users_df)} users and {len(properties_df)} properties")
    except FileNotFoundError as e:
        logger.error(f"Data not found: {e}")
        logger.error("Please run generate_embeddings.py first")
        return
    
    # Calculate all matches
    logger.info("\n[3/3] Calculating all match scores...")
    logger.info("This may take a few minutes...")
    
    results_df = matcher.calculate_all_matches()
    
    # Save results
    output_dir = settings.processed_data_dir
    output_file = output_dir / "all_match_scores.csv"
    results_df.to_csv(output_file, index=False)
    
    logger.info(f"✓ Saved results to: {output_file}")
    
    # Display summary statistics
    logger.info("\n" + "=" * 60)
    logger.info("BATCH MATCHING SUMMARY")
    logger.info("=" * 60)
    
    logger.info(f"\nTotal Match Scores Calculated: {len(results_df)}")
    logger.info(f"Average Match Score: {results_df['match_score'].mean():.2f}")
    logger.info(f"Median Match Score: {results_df['match_score'].median():.2f}")
    logger.info(f"Score Range: {results_df['match_score'].min():.2f} - {results_df['match_score'].max():.2f}")
    
    # Recommendation distribution
    logger.info("\nRecommendation Distribution:")
    recommendation_counts = results_df['recommendation'].value_counts()
    for rec, count in recommendation_counts.items():
        percentage = (count / len(results_df)) * 100
        logger.info(f"  {rec}: {count} ({percentage:.1f}%)")
    
    # Top matches per user
    logger.info("\nTop Match for Each User:")
    for user_id in users_df['user_id'].head(5):
        user_matches = results_df[results_df['user_id'] == user_id].sort_values('match_score', ascending=False)
        top_match = user_matches.iloc[0]
        logger.info(f"  User {user_id}: Property {top_match['property_id']} (Score: {top_match['match_score']:.1f})")
    
    logger.info("\n" + "=" * 60)


if __name__ == "__main__":
    main()
