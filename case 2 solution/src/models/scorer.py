"""
Scoring algorithms for property matching.
"""
import numpy as np
from typing import Dict, Tuple
from loguru import logger
from sklearn.metrics.pairwise import cosine_similarity

from ..config import settings


class PropertyScorer:
    """Calculate individual scoring components for property matching."""
    
    def __init__(self):
        """Initialize PropertyScorer with weights from settings."""
        self.weights = {
            'bedroom': settings.WEIGHT_BEDROOM,
            'bathroom': settings.WEIGHT_BATHROOM,
            'budget': settings.WEIGHT_BUDGET,
            'semantic': settings.WEIGHT_SEMANTIC
        }
        logger.info(f"PropertyScorer initialized with weights: {self.weights}")
    
    def bedroom_score(self, user_bedrooms: int, property_bedrooms: int) -> float:
        """
        Calculate bedroom matching score.
        
        Scoring logic:
        - Exact match: 100
        - ±1 difference: 70
        - ±2 difference: 40
        - >2 difference: 0
        
        Args:
            user_bedrooms: User's desired number of bedrooms
            property_bedrooms: Property's number of bedrooms
            
        Returns:
            Score from 0 to 100
        """
        diff = abs(user_bedrooms - property_bedrooms)
        
        if diff == 0:
            return 100.0
        elif diff == 1:
            return 70.0
        elif diff == 2:
            return 40.0
        else:
            return 0.0
    
    def bathroom_score(self, user_bathrooms: int, property_bathrooms: int) -> float:
        """
        Calculate bathroom matching score.
        
        Scoring logic:
        - Exact match: 100
        - ±1 difference: 60
        - >1 difference: 0
        
        Args:
            user_bathrooms: User's desired number of bathrooms
            property_bathrooms: Property's number of bathrooms
            
        Returns:
            Score from 0 to 100
        """
        diff = abs(user_bathrooms - property_bathrooms)
        
        if diff == 0:
            return 100.0
        elif diff == 1:
            return 60.0
        else:
            return 0.0
    
    def budget_score(self, user_budget: float, property_price: float) -> float:
        """
        Calculate budget/price compatibility score.
        
        Scoring logic:
        - Way under budget (≤70%): 60-100 (scaled)
        - Within budget (70-100%): 100
        - 10% over: 80
        - 20% over: 50
        - 30% over: 20
        - >30% over: 0
        
        Args:
            user_budget: User's budget
            property_price: Property's price
            
        Returns:
            Score from 0 to 100
        """
        ratio = property_price / user_budget
        
        if ratio <= 0.7:
            # Too cheap might indicate quality concerns
            # Scale from 60 to 100 based on how close to 70%
            return 60 + (ratio / 0.7) * 40
        elif ratio <= 1.0:
            # Within budget - perfect score
            return 100.0
        elif ratio <= 1.1:
            # 10% over budget
            return 80.0
        elif ratio <= 1.2:
            # 20% over budget
            return 50.0
        elif ratio <= 1.3:
            # 30% over budget
            return 20.0
        else:
            # More than 30% over budget
            return 0.0
    
    def semantic_score(self, user_embedding: np.ndarray, 
                      property_embedding: np.ndarray) -> float:
        """
        Calculate semantic similarity score using cosine similarity.
        
        Args:
            user_embedding: User description embedding
            property_embedding: Property description embedding
            
        Returns:
            Score from 0 to 100
        """
        # Ensure embeddings are 2D
        if user_embedding.ndim == 1:
            user_embedding = user_embedding.reshape(1, -1)
        if property_embedding.ndim == 1:
            property_embedding = property_embedding.reshape(1, -1)
        
        # Calculate cosine similarity
        similarity = cosine_similarity(user_embedding, property_embedding)[0, 0]
        
        # Convert from [-1, 1] to [0, 100]
        score = ((similarity + 1) / 2) * 100
        
        return float(score)
    
    def calculate_component_scores(self, 
                                   user_data: Dict,
                                   property_data: Dict,
                                   user_embedding: np.ndarray,
                                   property_embedding: np.ndarray) -> Dict[str, float]:
        """
        Calculate all component scores.
        
        Args:
            user_data: Dictionary with user information
            property_data: Dictionary with property information
            user_embedding: User description embedding
            property_embedding: Property description embedding
            
        Returns:
            Dictionary with all component scores
        """
        scores = {
            'bedroom_score': self.bedroom_score(
                user_data['bedrooms'],
                property_data['bedrooms']
            ),
            'bathroom_score': self.bathroom_score(
                user_data['bathrooms'],
                property_data['bathrooms']
            ),
            'budget_score': self.budget_score(
                user_data['budget'],
                property_data['price']
            ),
            'semantic_score': self.semantic_score(
                user_embedding,
                property_embedding
            )
        }
        
        return scores
    
    def calculate_final_score(self, component_scores: Dict[str, float]) -> float:
        """
        Calculate final weighted match score.
        
        Args:
            component_scores: Dictionary with all component scores
            
        Returns:
            Final match score from 0 to 100
        """
        final_score = (
            self.weights['bedroom'] * component_scores['bedroom_score'] +
            self.weights['bathroom'] * component_scores['bathroom_score'] +
            self.weights['budget'] * component_scores['budget_score'] +
            self.weights['semantic'] * component_scores['semantic_score']
        )
        
        return round(final_score, 2)
    
    def get_recommendation(self, score: float) -> str:
        """
        Get recommendation text based on match score.
        
        Args:
            score: Match score from 0 to 100
            
        Returns:
            Recommendation string
        """
        if score >= 90:
            return "Excellent Match"
        elif score >= 80:
            return "Very Good Match"
        elif score >= 70:
            return "Good Match"
        elif score >= 60:
            return "Fair Match"
        elif score >= 50:
            return "Moderate Match"
        else:
            return "Poor Match"
    
    def get_explanation(self, component_scores: Dict[str, float], 
                       final_score: float) -> str:
        """
        Generate explanation for the match score.
        
        Args:
            component_scores: Dictionary with component scores
            final_score: Final match score
            
        Returns:
            Explanation string
        """
        explanations = []
        
        # Bedroom explanation
        if component_scores['bedroom_score'] == 100:
            explanations.append("perfect bedroom match")
        elif component_scores['bedroom_score'] >= 70:
            explanations.append("good bedroom match")
        elif component_scores['bedroom_score'] >= 40:
            explanations.append("acceptable bedroom difference")
        else:
            explanations.append("significant bedroom mismatch")
        
        # Bathroom explanation
        if component_scores['bathroom_score'] == 100:
            explanations.append("perfect bathroom match")
        elif component_scores['bathroom_score'] >= 60:
            explanations.append("acceptable bathroom difference")
        else:
            explanations.append("bathroom mismatch")
        
        # Budget explanation
        if component_scores['budget_score'] == 100:
            explanations.append("within budget")
        elif component_scores['budget_score'] >= 80:
            explanations.append("slightly over budget")
        elif component_scores['budget_score'] >= 50:
            explanations.append("moderately over budget")
        elif component_scores['budget_score'] > 0:
            explanations.append("significantly over budget")
        else:
            explanations.append("far exceeds budget")
        
        # Semantic explanation
        if component_scores['semantic_score'] >= 80:
            explanations.append("strong semantic alignment")
        elif component_scores['semantic_score'] >= 60:
            explanations.append("moderate semantic alignment")
        else:
            explanations.append("limited semantic alignment")
        
        explanation = f"Property shows {', '.join(explanations)}."
        
        return explanation
