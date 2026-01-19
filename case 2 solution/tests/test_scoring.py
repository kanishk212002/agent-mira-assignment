"""
Tests for scoring algorithms.
"""
import pytest
import numpy as np
from src.models.scorer import PropertyScorer


@pytest.fixture
def scorer():
    """Create a PropertyScorer instance."""
    return PropertyScorer()


class TestBedroomScore:
    """Tests for bedroom scoring."""
    
    def test_exact_match(self, scorer):
        """Test exact bedroom match."""
        assert scorer.bedroom_score(3, 3) == 100.0
    
    def test_one_difference(self, scorer):
        """Test ±1 bedroom difference."""
        assert scorer.bedroom_score(3, 2) == 70.0
        assert scorer.bedroom_score(3, 4) == 70.0
    
    def test_two_difference(self, scorer):
        """Test ±2 bedroom difference."""
        assert scorer.bedroom_score(3, 1) == 40.0
        assert scorer.bedroom_score(3, 5) == 40.0
    
    def test_large_difference(self, scorer):
        """Test >2 bedroom difference."""
        assert scorer.bedroom_score(3, 6) == 0.0
        assert scorer.bedroom_score(5, 1) == 0.0


class TestBathroomScore:
    """Tests for bathroom scoring."""
    
    def test_exact_match(self, scorer):
        """Test exact bathroom match."""
        assert scorer.bathroom_score(2, 2) == 100.0
    
    def test_one_difference(self, scorer):
        """Test ±1 bathroom difference."""
        assert scorer.bathroom_score(2, 1) == 60.0
        assert scorer.bathroom_score(2, 3) == 60.0
    
    def test_large_difference(self, scorer):
        """Test >1 bathroom difference."""
        assert scorer.bathroom_score(2, 4) == 0.0
        assert scorer.bathroom_score(4, 1) == 0.0


class TestBudgetScore:
    """Tests for budget scoring."""
    
    def test_within_budget(self, scorer):
        """Test property within budget."""
        assert scorer.budget_score(500000, 500000) == 100.0
        assert scorer.budget_score(500000, 400000) == 100.0
        assert scorer.budget_score(500000, 350000) == 100.0
    
    def test_slightly_over_budget(self, scorer):
        """Test property slightly over budget."""
        assert scorer.budget_score(500000, 550000) == 80.0  # 10% over
    
    def test_moderately_over_budget(self, scorer):
        """Test property moderately over budget."""
        assert scorer.budget_score(500000, 600000) == 50.0  # 20% over
    
    def test_significantly_over_budget(self, scorer):
        """Test property significantly over budget."""
        assert scorer.budget_score(500000, 650000) == 20.0  # 30% over
    
    def test_way_over_budget(self, scorer):
        """Test property way over budget."""
        assert scorer.budget_score(500000, 700000) == 0.0  # 40% over
    
    def test_too_cheap(self, scorer):
        """Test property that's very cheap (quality concern)."""
        score = scorer.budget_score(500000, 300000)  # 60% of budget
        assert 60 <= score < 100


class TestSemanticScore:
    """Tests for semantic similarity scoring."""
    
    def test_identical_embeddings(self, scorer):
        """Test identical embeddings."""
        embedding = np.array([1.0, 0.0, 0.0])
        score = scorer.semantic_score(embedding, embedding)
        assert score == 100.0
    
    def test_opposite_embeddings(self, scorer):
        """Test completely opposite embeddings."""
        emb1 = np.array([1.0, 0.0, 0.0])
        emb2 = np.array([-1.0, 0.0, 0.0])
        score = scorer.semantic_score(emb1, emb2)
        assert score == 0.0
    
    def test_orthogonal_embeddings(self, scorer):
        """Test orthogonal embeddings (no similarity)."""
        emb1 = np.array([1.0, 0.0, 0.0])
        emb2 = np.array([0.0, 1.0, 0.0])
        score = scorer.semantic_score(emb1, emb2)
        assert 45 <= score <= 55  # Should be around 50


class TestFinalScore:
    """Tests for final score calculation."""
    
    def test_perfect_match(self, scorer):
        """Test perfect match across all components."""
        component_scores = {
            'bedroom_score': 100.0,
            'bathroom_score': 100.0,
            'budget_score': 100.0,
            'semantic_score': 100.0
        }
        final_score = scorer.calculate_final_score(component_scores)
        assert final_score == 100.0
    
    def test_weighted_average(self, scorer):
        """Test weighted average calculation."""
        component_scores = {
            'bedroom_score': 100.0,  # 15% weight
            'bathroom_score': 100.0,  # 10% weight
            'budget_score': 100.0,   # 15% weight
            'semantic_score': 80.0   # 60% weight
        }
        final_score = scorer.calculate_final_score(component_scores)
        expected = 0.15*100 + 0.10*100 + 0.15*100 + 0.60*80
        assert final_score == pytest.approx(expected, rel=0.01)


class TestRecommendation:
    """Tests for recommendation generation."""
    
    def test_excellent_match(self, scorer):
        """Test excellent match recommendation."""
        assert scorer.get_recommendation(95) == "Excellent Match"
    
    def test_very_good_match(self, scorer):
        """Test very good match recommendation."""
        assert scorer.get_recommendation(85) == "Very Good Match"
    
    def test_good_match(self, scorer):
        """Test good match recommendation."""
        assert scorer.get_recommendation(75) == "Good Match"
    
    def test_fair_match(self, scorer):
        """Test fair match recommendation."""
        assert scorer.get_recommendation(65) == "Fair Match"
    
    def test_moderate_match(self, scorer):
        """Test moderate match recommendation."""
        assert scorer.get_recommendation(55) == "Moderate Match"
    
    def test_poor_match(self, scorer):
        """Test poor match recommendation."""
        assert scorer.get_recommendation(30) == "Poor Match"
