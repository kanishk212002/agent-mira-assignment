"""
Main property matching engine that coordinates all components.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from loguru import logger

from .embeddings import EmbeddingGenerator
from .scorer import PropertyScorer
from ..config import settings


class PropertyMatcher:
    """Main property matching engine."""
    
    def __init__(self, use_chromadb: bool = True):
        """
        Initialize PropertyMatcher.
        
        Args:
            use_chromadb: Whether to use ChromaDB for embeddings
        """
        logger.info("Initializing PropertyMatcher...")
        
        self.embedding_generator = EmbeddingGenerator(use_chromadb=use_chromadb)
        self.scorer = PropertyScorer()
        self.use_chromadb = use_chromadb
        
        # Data storage
        self.users_df: Optional[pd.DataFrame] = None
        self.properties_df: Optional[pd.DataFrame] = None
        self.user_embeddings: Optional[np.ndarray] = None
        self.property_embeddings: Optional[np.ndarray] = None
        
        logger.info("PropertyMatcher initialized")
    
    def load_data(self, users_df: pd.DataFrame, properties_df: pd.DataFrame):
        """
        Load user and property data.
        
        Args:
            users_df: Processed users DataFrame
            properties_df: Processed properties DataFrame
        """
        self.users_df = users_df.copy()
        self.properties_df = properties_df.copy()
        
        logger.info(f"Loaded {len(users_df)} users and {len(properties_df)} properties")
    
    def generate_all_embeddings(self):
        """Generate embeddings for all users and properties."""
        if self.users_df is None or self.properties_df is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        logger.info("Generating all embeddings...")
        
        self.user_embeddings = self.embedding_generator.store_user_embeddings(self.users_df)
        self.property_embeddings = self.embedding_generator.store_property_embeddings(self.properties_df)
        
        logger.info("All embeddings generated and stored")
    
    def load_existing_embeddings(self):
        """Load previously generated embeddings."""
        logger.info("Loading existing embeddings...")
        
        self.user_embeddings, self.property_embeddings = (
            self.embedding_generator.load_embeddings_from_file()
        )
        
        logger.info("Embeddings loaded successfully")
    
    def calculate_match(self, user_id: int, property_id: int) -> Dict:
        """
        Calculate match score for a specific user-property pair.
        
        Args:
            user_id: User ID
            property_id: Property ID
            
        Returns:
            Dictionary with match score and details
        """
        # Get user data
        user_row = self.users_df[self.users_df['user_id'] == user_id]
        if user_row.empty:
            raise ValueError(f"User {user_id} not found")
        user_data = user_row.iloc[0].to_dict()
        
        # Get property data
        property_row = self.properties_df[self.properties_df['property_id'] == property_id]
        if property_row.empty:
            raise ValueError(f"Property {property_id} not found")
        property_data = property_row.iloc[0].to_dict()
        
        # Get embeddings
        if self.use_chromadb:
            user_embedding = self.embedding_generator.get_user_embedding(user_id)
            property_embedding = self.embedding_generator.get_property_embedding(property_id)
        else:
            user_idx = self.users_df[self.users_df['user_id'] == user_id].index[0]
            property_idx = self.properties_df[self.properties_df['property_id'] == property_id].index[0]
            user_embedding = self.user_embeddings[user_idx]
            property_embedding = self.property_embeddings[property_idx]
        
        # Calculate component scores
        component_scores = self.scorer.calculate_component_scores(
            user_data, property_data, user_embedding, property_embedding
        )
        
        # Calculate final score
        final_score = self.scorer.calculate_final_score(component_scores)
        
        # Get recommendation and explanation
        recommendation = self.scorer.get_recommendation(final_score)
        explanation = self.scorer.get_explanation(component_scores, final_score)
        
        result = {
            'user_id': user_id,
            'property_id': property_id,
            'match_score': final_score,
            'recommendation': recommendation,
            'explanation': explanation,
            'breakdown': component_scores,
            'user_details': {
                'budget': user_data['budget'],
                'bedrooms': user_data['bedrooms'],
                'bathrooms': user_data['bathrooms'],
                'description': user_data['description']
            },
            'property_details': {
                'price': property_data['price'],
                'bedrooms': property_data['bedrooms'],
                'bathrooms': property_data['bathrooms'],
                'living_area': property_data['living_area'],
                'description': property_data['description']
            }
        }
        
        return result
    
    def calculate_batch_matches(self, user_id: int, property_ids: Optional[List[int]] = None) -> List[Dict]:
        """
        Calculate match scores for a user against multiple properties.
        
        Args:
            user_id: User ID
            property_ids: List of property IDs. If None, match against all properties.
            
        Returns:
            List of match results sorted by score (descending)
        """
        if property_ids is None:
            property_ids = self.properties_df['property_id'].tolist()
        
        logger.info(f"Calculating matches for user {user_id} against {len(property_ids)} properties")
        
        results = []
        for prop_id in property_ids:
            try:
                result = self.calculate_match(user_id, prop_id)
                results.append(result)
            except Exception as e:
                logger.error(f"Error calculating match for user {user_id} and property {prop_id}: {e}")
        
        # Sort by match score (descending)
        results.sort(key=lambda x: x['match_score'], reverse=True)
        
        return results
    
    def get_top_matches(self, user_id: int, top_n: int = 5) -> List[Dict]:
        """
        Get top N property matches for a user.
        
        Args:
            user_id: User ID
            top_n: Number of top matches to return
            
        Returns:
            List of top N match results
        """
        all_matches = self.calculate_batch_matches(user_id)
        return all_matches[:top_n]
    
    def calculate_all_matches(self) -> pd.DataFrame:
        """
        Calculate match scores for all user-property pairs.
        
        Returns:
            DataFrame with all match scores
        """
        logger.info("Calculating all user-property match scores...")
        
        results = []
        
        for user_id in self.users_df['user_id']:
            matches = self.calculate_batch_matches(user_id)
            for match in matches:
                results.append({
                    'user_id': match['user_id'],
                    'property_id': match['property_id'],
                    'match_score': match['match_score'],
                    'recommendation': match['recommendation'],
                    'bedroom_score': match['breakdown']['bedroom_score'],
                    'bathroom_score': match['breakdown']['bathroom_score'],
                    'budget_score': match['breakdown']['budget_score'],
                    'semantic_score': match['breakdown']['semantic_score']
                })
        
        results_df = pd.DataFrame(results)
        
        logger.info(f"Calculated {len(results_df)} total match scores")
        
        return results_df
    
    def calculate_match_from_raw_input(self, user_input: Dict, property_input: Dict) -> Dict:
        """
        Calculate match score from raw user and property input (without IDs).
        Useful for API endpoints with custom input.
        
        Args:
            user_input: Dict with user preferences (budget, bedrooms, bathrooms, description)
            property_input: Dict with property characteristics (price, bedrooms, bathrooms, living_area, description)
            
        Returns:
            Dictionary with match score and details
        """
        # Generate embeddings for descriptions
        user_embedding = self.embedding_generator.model.encode([user_input['description']])[0]
        property_embedding = self.embedding_generator.model.encode([property_input['description']])[0]
        
        # Calculate component scores
        component_scores = self.scorer.calculate_component_scores(
            user_input, property_input, user_embedding, property_embedding
        )
        
        # Calculate final score
        final_score = self.scorer.calculate_final_score(component_scores)
        
        # Get recommendation and explanation
        recommendation = self.scorer.get_recommendation(final_score)
        explanation = self.scorer.get_explanation(component_scores, final_score)
        
        result = {
            'match_score': final_score,
            'recommendation': recommendation,
            'explanation': explanation,
            'breakdown': component_scores
        }
        
        return result
    
    def find_similar_properties_chromadb(self, user_id: int, top_k: int = 10) -> List[Dict]:
        """
        Find similar properties using ChromaDB's built-in similarity search.
        This is faster than calculating all matches.
        
        Args:
            user_id: User ID
            top_k: Number of similar properties to return
            
        Returns:
            List of similar property matches
        """
        if not self.use_chromadb:
            raise ValueError("ChromaDB not enabled")
        
        logger.info(f"Finding top {top_k} similar properties for user {user_id} using ChromaDB")
        
        similar_props = self.embedding_generator.find_similar_properties(user_id, top_k)
        
        # Calculate full match scores for these properties
        results = []
        for prop in similar_props:
            prop_id = prop['property_id']
            try:
                match_result = self.calculate_match(user_id, prop_id)
                match_result['semantic_similarity'] = prop['similarity']
                results.append(match_result)
            except Exception as e:
                logger.error(f"Error calculating match for property {prop_id}: {e}")
        
        # Sort by final match score
        results.sort(key=lambda x: x['match_score'], reverse=True)
        
        return results
