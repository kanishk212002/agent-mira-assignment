"""
Tests for API endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from src.api.app import app

client = TestClient(app)


class TestHealthEndpoint:
    """Tests for health check endpoint."""
    
    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "version" in data
        assert "model" in data


class TestRootEndpoint:
    """Tests for root endpoint."""
    
    def test_root(self):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data


class TestMatchEndpoint:
    """Tests for match calculation endpoint."""
    
    def test_match_calculation(self):
        """Test match calculation with valid input."""
        payload = {
            "user": {
                "budget": 500000,
                "bedrooms": 3,
                "bathrooms": 2,
                "description": "I want a modern apartment in the city with a gym and pool"
            },
            "property": {
                "price": 480000,
                "bedrooms": 3,
                "bathrooms": 2,
                "living_area": 1800,
                "description": "Modern downtown condo with fitness center and parking"
            }
        }
        
        response = client.post("/api/v1/match", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "match_score" in data
        assert "recommendation" in data
        assert "explanation" in data
        assert "breakdown" in data
        
        # Check score is in valid range
        assert 0 <= data["match_score"] <= 100
    
    def test_match_invalid_budget(self):
        """Test match calculation with invalid budget."""
        payload = {
            "user": {
                "budget": -100,  # Invalid negative budget
                "bedrooms": 3,
                "bathrooms": 2,
                "description": "Test description"
            },
            "property": {
                "price": 480000,
                "bedrooms": 3,
                "bathrooms": 2,
                "living_area": 1800,
                "description": "Test property"
            }
        }
        
        response = client.post("/api/v1/match", json=payload)
        assert response.status_code == 422  # Validation error


class TestDataEndpoints:
    """Tests for data listing endpoints."""
    
    def test_list_users(self):
        """Test listing users endpoint."""
        response = client.get("/api/v1/users")
        
        # May return 503 if data not loaded, otherwise 200
        assert response.status_code in [200, 503]
        
        if response.status_code == 200:
            data = response.json()
            assert "total_users" in data
            assert "users" in data
    
    def test_list_properties(self):
        """Test listing properties endpoint."""
        response = client.get("/api/v1/properties")
        
        # May return 503 if data not loaded, otherwise 200
        assert response.status_code in [200, 503]
        
        if response.status_code == 200:
            data = response.json()
            assert "total_properties" in data
            assert "properties" in data
