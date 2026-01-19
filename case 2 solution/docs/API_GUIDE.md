# API Documentation - Property Matching System

Complete guide to using the Property Matching API.

## Base URL

```
http://localhost:8000
```

## Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Authentication

Currently, the API does not require authentication. For production deployment, add API key authentication.

## Endpoints

### 1. Health Check

Check API health and configuration.

**Endpoint:** `GET /api/v1/health`

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "model": "paraphrase-MiniLM-L6-v2",
  "chromadb_enabled": true
}
```

### 2. Calculate Single Match

Calculate match score for custom user-property pair.

**Endpoint:** `POST /api/v1/match`

**Request Body:**
```json
{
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
```

**Response:**
```json
{
  "match_score": 87.5,
  "recommendation": "Very Good Match",
  "explanation": "Property shows perfect bedroom match, perfect bathroom match, within budget, strong semantic alignment.",
  "breakdown": {
    "bedroom_score": 100.0,
    "bathroom_score": 100.0,
    "budget_score": 100.0,
    "semantic_score": 82.3
  }
}
```

**Validation Rules:**
- `budget` / `price`: Must be > 0
- `bedrooms` / `bathrooms`: Must be between 1-10
- `description`: Minimum 10 characters
- `living_area`: Must be > 0

### 3. Get Specific Match

Get match score for existing user-property pair from database.

**Endpoint:** `GET /api/v1/match/{user_id}/{property_id}`

**Example:** `GET /api/v1/match/1/15`

**Response:**
```json
{
  "user_id": 1,
  "property_id": 15,
  "match_score": 92.3,
  "recommendation": "Excellent Match",
  "explanation": "Property shows perfect bedroom match...",
  "breakdown": {
    "bedroom_score": 100.0,
    "bathroom_score": 100.0,
    "budget_score": 95.0,
    "semantic_score": 90.5
  },
  "user_details": {
    "budget": 500000,
    "bedrooms": 3,
    "bathrooms": 2,
    "description": "I've always dreamed of..."
  },
  "property_details": {
    "price": 480000,
    "bedrooms": 3,
    "bathrooms": 2,
    "living_area": 1800,
    "description": "Modern downtown apartment..."
  }
}
```

### 4. Batch Match

Calculate matches for one user against multiple (or all) properties.

**Endpoint:** `POST /api/v1/batch-match`

**Request Body:**
```json
{
  "user_id": 1,
  "property_ids": [1, 2, 3, 4, 5]  // Optional, if null matches against all
}
```

**Response:**
```json
{
  "user_id": 1,
  "total_properties": 5,
  "matches": [
    {
      "property_id": 15,
      "match_score": 92.3,
      "recommendation": "Excellent Match"
    },
    {
      "property_id": 8,
      "match_score": 87.1,
      "recommendation": "Very Good Match"
    },
    ...
  ]
}
```

### 5. Top Matches

Get top N matches for a user.

**Endpoint:** `GET /api/v1/top-matches/{user_id}`

**Query Parameters:**
- `top_n`: Number of top matches (default: 5)

**Example:** `GET /api/v1/top-matches/1?top_n=10`

**Response:**
```json
{
  "user_id": 1,
  "top_n": 10,
  "matches": [
    {
      "user_id": 1,
      "property_id": 15,
      "match_score": 92.3,
      "recommendation": "Excellent Match",
      "explanation": "...",
      "breakdown": {...},
      "user_details": {...},
      "property_details": {...}
    },
    ...
  ]
}
```

### 6. List Users

Get all users in the system.

**Endpoint:** `GET /api/v1/users`

**Response:**
```json
{
  "total_users": 25,
  "users": [
    {
      "user_id": 1,
      "budget": 500000,
      "bedrooms": 3,
      "bathrooms": 2,
      "description": "I've always dreamed of..."
    },
    ...
  ]
}
```

### 7. Get User Details

Get details of a specific user.

**Endpoint:** `GET /api/v1/users/{user_id}`

**Example:** `GET /api/v1/users/1`

**Response:**
```json
{
  "user_id": 1,
  "budget": 500000,
  "bedrooms": 3,
  "bathrooms": 2,
  "description": "I've always dreamed of..."
}
```

### 8. List Properties

Get all properties in the system.

**Endpoint:** `GET /api/v1/properties`

**Response:**
```json
{
  "total_properties": 30,
  "properties": [
    {
      "property_id": 1,
      "price": 800000,
      "bedrooms": 5,
      "bathrooms": 2,
      "living_area": 2668,
      "description": "A hidden gem nestled among..."
    },
    ...
  ]
}
```

### 9. Get Property Details

Get details of a specific property.

**Endpoint:** `GET /api/v1/properties/{property_id}`

**Example:** `GET /api/v1/properties/15`

**Response:**
```json
{
  "property_id": 15,
  "price": 480000,
  "bedrooms": 3,
  "bathrooms": 2,
  "living_area": 1800,
  "description": "Modern downtown condo..."
}
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid input data"
}
```

### 404 Not Found
```json
{
  "detail": "User 999 not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "user", "budget"],
      "msg": "ensure this value is greater than 0",
      "type": "value_error.number.not_gt"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error message"
}
```

### 503 Service Unavailable
```json
{
  "detail": "Data not loaded. Please run preprocessing first."
}
```

## Usage Examples

### Python

```python
import requests

BASE_URL = "http://localhost:8000"

# 1. Health check
response = requests.get(f"{BASE_URL}/api/v1/health")
print(response.json())

# 2. Calculate custom match
match_data = {
    "user": {
        "budget": 500000,
        "bedrooms": 3,
        "bathrooms": 2,
        "description": "Modern apartment with gym"
    },
    "property": {
        "price": 480000,
        "bedrooms": 3,
        "bathrooms": 2,
        "living_area": 1800,
        "description": "Downtown condo with fitness center"
    }
}
response = requests.post(f"{BASE_URL}/api/v1/match", json=match_data)
result = response.json()
print(f"Match Score: {result['match_score']}")

# 3. Get top matches for user
response = requests.get(f"{BASE_URL}/api/v1/top-matches/1?top_n=5")
matches = response.json()
print(f"Top 5 matches for User 1:")
for match in matches['matches'][:5]:
    print(f"  Property {match['property_id']}: {match['match_score']:.1f}")

# 4. Get all users
response = requests.get(f"{BASE_URL}/api/v1/users")
users = response.json()
print(f"Total users: {users['total_users']}")
```

### JavaScript (Fetch)

```javascript
const BASE_URL = 'http://localhost:8000';

// Calculate match
async function calculateMatch() {
  const response = await fetch(`${BASE_URL}/api/v1/match`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      user: {
        budget: 500000,
        bedrooms: 3,
        bathrooms: 2,
        description: 'Modern apartment with gym'
      },
      property: {
        price: 480000,
        bedrooms: 3,
        bathrooms: 2,
        living_area: 1800,
        description: 'Downtown condo with fitness center'
      }
    })
  });
  
  const result = await response.json();
  console.log('Match Score:', result.match_score);
}

// Get top matches
async function getTopMatches(userId, topN = 5) {
  const response = await fetch(
    `${BASE_URL}/api/v1/top-matches/${userId}?top_n=${topN}`
  );
  const matches = await response.json();
  return matches;
}
```

### cURL

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Calculate match
curl -X POST http://localhost:8000/api/v1/match \
  -H "Content-Type: application/json" \
  -d '{
    "user": {
      "budget": 500000,
      "bedrooms": 3,
      "bathrooms": 2,
      "description": "Modern apartment with gym"
    },
    "property": {
      "price": 480000,
      "bedrooms": 3,
      "bathrooms": 2,
      "living_area": 1800,
      "description": "Downtown condo with fitness center"
    }
  }'

# Get top matches
curl "http://localhost:8000/api/v1/top-matches/1?top_n=5"

# List all users
curl http://localhost:8000/api/v1/users
```

## Rate Limiting

Currently not implemented. For production, consider adding rate limiting.

## CORS

CORS is enabled for all origins in development. For production, restrict to specific domains in `src/api/app.py`.

## Performance

- **Cold start**: ~2-3 seconds (model loading)
- **Match calculation**: ~50-100ms per match
- **Batch matching**: ~5ms per match (when model is warm)
- **Top-N search**: ~100-200ms (using ChromaDB optimization)

## Best Practices

1. **Cache results**: Cache frequently accessed matches
2. **Batch requests**: Use batch-match for multiple properties
3. **Use top-matches**: More efficient than calculating all matches
4. **Handle errors**: Always check response status codes
5. **Validate input**: Use the schema examples as reference
