"""
Script to test the API with sample requests
"""
import requests
import json
from pprint import pprint

# API base URL
BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint"""
    print("\n" + "="*60)
    print("Testing Health Endpoint")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    pprint(response.json())


def test_model_info():
    """Test model info endpoint"""
    print("\n" + "="*60)
    print("Testing Model Info Endpoint")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/model_info")
    print(f"Status Code: {response.status_code}")
    pprint(response.json())


def test_single_prediction():
    """Test single prediction endpoint"""
    print("\n" + "="*60)
    print("Testing Single Prediction Endpoint")
    print("="*60)
    
    # Sample property data
    data = {
        "location": "CityA",
        "size": 2500,
        "bedrooms": 3,
        "bathrooms": 2,
        "year_built": 2010,
        "condition": "Good",
        "type": "Single Family",
        "date_sold": "15-01-2024"
    }
    
    print("\nRequest Data:")
    pprint(data)
    
    response = requests.post(f"{BASE_URL}/predict", json=data)
    print(f"\nStatus Code: {response.status_code}")
    print("\nResponse:")
    pprint(response.json())


def test_batch_prediction():
    """Test batch prediction endpoint"""
    print("\n" + "="*60)
    print("Testing Batch Prediction Endpoint")
    print("="*60)
    
    # Sample batch data
    data = {
        "properties": [
            {
                "location": "CityA",
                "size": 2500,
                "bedrooms": 3,
                "bathrooms": 2,
                "year_built": 2010,
                "condition": "Good",
                "type": "Single Family",
                "date_sold": "15-01-2024"
            },
            {
                "location": "CityB",
                "size": 3000,
                "bedrooms": 4,
                "bathrooms": 3,
                "year_built": 2015,
                "condition": "New",
                "type": "Single Family",
                "date_sold": "20-01-2024"
            },
            {
                "location": "CityC",
                "size": 1800,
                "bedrooms": 2,
                "bathrooms": 2,
                "year_built": 2005,
                "condition": "Fair",
                "type": "Single Family",
                "date_sold": "10-01-2024"
            }
        ],
        "use_multiprocessing": True
    }
    
    print(f"\nRequesting predictions for {len(data['properties'])} properties")
    
    response = requests.post(f"{BASE_URL}/predict_batch", json=data)
    print(f"\nStatus Code: {response.status_code}")
    print("\nResponse:")
    result = response.json()
    print(f"Total Properties: {result.get('total_properties')}")
    print(f"Processing Time: {result.get('processing_time'):.3f} seconds")
    print("\nPredictions:")
    for idx, pred in enumerate(result.get('predictions', []), 1):
        print(f"\n  Property {idx}:")
        print(f"    Predicted Price: ${pred['predicted_price']:,.2f}")
        print(f"    Confidence Interval: ${pred['confidence_interval'][0]:,.2f} - ${pred['confidence_interval'][1]:,.2f}")
        if 'price_per_sqft' in pred:
            print(f"    Price per Sq Ft: ${pred['price_per_sqft']:.2f}")


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("HOUSE PRICE PREDICTION API - TEST SUITE")
    print("="*60)
    print(f"\nAPI URL: {BASE_URL}")
    print("\nMake sure the API is running before running these tests!")
    print("Start API with: uvicorn src.api.app:app --reload")
    
    try:
        # Test health
        test_health()
        
        # Test model info
        test_model_info()
        
        # Test single prediction
        test_single_prediction()
        
        # Test batch prediction
        test_batch_prediction()
        
        print("\n" + "="*60)
        print("ALL TESTS COMPLETED")
        print("="*60 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to API")
        print("Make sure the API is running on", BASE_URL)
        print("Start it with: uvicorn src.api.app:app --reload")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")


if __name__ == "__main__":
    main()
