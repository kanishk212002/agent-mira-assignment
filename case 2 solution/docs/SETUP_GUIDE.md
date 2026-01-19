# Setup Guide - Property Matching System

This guide will walk you through setting up and running the Property Matching System.

## Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- 4GB+ RAM (for running embeddings)
- (Optional) Docker for containerized deployment

## Installation Steps

### 1. Clone or Navigate to Project Directory

```bash
cd "case 2 solution"
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- Core data processing libraries (pandas, numpy, openpyxl)
- Machine learning libraries (sentence-transformers, scikit-learn)
- ChromaDB for vector storage
- FastAPI for API
- Streamlit for UI
- Testing and utility libraries

### 4. Configure Environment

Copy the example environment file:

```bash
copy .env.example .env  # Windows
cp .env.example .env    # Mac/Linux
```

Edit `.env` if you want to customize:
- Model names
- Scoring weights
- Paths
- API settings

### 5. Prepare Your Data

Place your Excel data file in the `data/raw/` directory:

```
data/raw/Case Study 2 Data.xlsx
```

The file should contain two sheets:
- `User Data`: User preferences
- `Property Data`: Property characteristics

## Running the System

### Step 1: Generate Embeddings

This is a **one-time setup** step that processes data and generates embeddings:

```bash
python scripts/generate_embeddings.py
```

This script will:
1. Load raw data from Excel
2. Preprocess and clean data
3. Generate text embeddings using Sentence Transformers
4. Store embeddings in ChromaDB and numpy files
5. Save processed data to CSV

**Expected output:**
```
[Step 1/4] Loading raw data...
✓ Loaded 25 users and 30 properties

[Step 2/4] Preprocessing data...
✓ Data preprocessing complete

[Step 3/4] Saving processed data...
✓ Saved to: data/processed

[Step 4/4] Generating embeddings...
✓ EMBEDDING GENERATION COMPLETE!
```

**Time:** 1-2 minutes on first run (model download + embedding generation)

### Step 2: Start the API (Optional)

Launch the FastAPI backend:

```bash
uvicorn src.api.app:app --reload --host 0.0.0.0 --port 8000
```

**API will be available at:**
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Step 3: Start the UI

Launch the Streamlit user interface:

```bash
streamlit run ui/app.py
```

**UI will be available at:**
- http://localhost:8501

The browser should open automatically.

## Using the System

### Option 1: Web UI (Recommended for Non-Technical Users)

1. Open http://localhost:8501 in your browser
2. Choose between two modes:
   - **Find Matches for Existing User**: Select a user from the dataset
   - **Custom Match Calculation**: Enter custom preferences

#### Mode 1: Find Matches for Existing User
- Select a user ID from the dropdown
- Choose how many top matches to find
- Click "Find Matches"
- View detailed results with scores and breakdowns

#### Mode 2: Custom Match Calculation
- Enter user preferences (budget, bedrooms, bathrooms, description)
- Enter property characteristics (price, bedrooms, bathrooms, area, description)
- Click "Calculate Match Score"
- View match score with detailed breakdown

### Option 2: API (Recommended for Integration)

#### Using the Interactive Docs:
1. Go to http://localhost:8000/docs
2. Try out different endpoints
3. See request/response examples

#### Using cURL:

**Calculate custom match:**
```bash
curl -X POST "http://localhost:8000/api/v1/match" \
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
```

**Get top matches for user:**
```bash
curl "http://localhost:8000/api/v1/top-matches/1?top_n=5"
```

#### Using Python:
```python
import requests

# Calculate match
response = requests.post(
    "http://localhost:8000/api/v1/match",
    json={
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
)

result = response.json()
print(f"Match Score: {result['match_score']}")
```

### Option 3: Python Scripts

#### Test the system:
```bash
python scripts/test_system.py
```

#### Generate all match scores (batch processing):
```bash
python scripts/batch_matching.py
```

This creates `data/processed/all_match_scores.csv` with scores for all user-property pairs.

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_scoring.py -v

# Run specific test
pytest tests/test_scoring.py::TestBedroomScore::test_exact_match -v
```

## Docker Deployment (Production)

### Build and Run with Docker Compose:

```bash
# Build and start services
docker-compose up --build

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

**Services:**
- API: http://localhost:8000
- UI: http://localhost:8501

### Build Individual Containers:

```bash
# Build API
docker build -t property-matching-api .

# Build UI
docker build -t property-matching-ui -f Dockerfile.ui .

# Run API
docker run -p 8000:8000 -v $(pwd)/data:/app/data property-matching-api

# Run UI
docker run -p 8501:8501 property-matching-ui
```

## Directory Structure

After setup, your directory should look like:

```
case 2 solution/
├── data/
│   ├── raw/                    # Original Excel file
│   ├── processed/              # Processed CSV files
│   │   ├── users_processed.csv
│   │   ├── properties_processed.csv
│   │   └── all_match_scores.csv (after batch matching)
│   ├── embeddings/             # Cached embeddings
│   │   ├── user_embeddings.npy
│   │   └── property_embeddings.npy
│   └── chromadb/               # ChromaDB vector storage
├── logs/                       # Application logs
│   └── api.log
└── [other files...]
```

## Troubleshooting

### Issue: "Data file not found"
**Solution:** Ensure `Case Study 2 Data.xlsx` is in `data/raw/` directory

### Issue: "Processed data not found"
**Solution:** Run `python scripts/generate_embeddings.py` first

### Issue: "ChromaDB error"
**Solution:** Delete `data/chromadb/` directory and regenerate embeddings

### Issue: "Model download slow"
**Solution:** The first run downloads the sentence transformer model (~80MB). This is cached for future runs.

### Issue: "Port already in use"
**Solution:** 
- For API: Use different port: `uvicorn src.api.app:app --port 8001`
- For UI: Use different port: `streamlit run ui/app.py --server.port 8502`

### Issue: "Out of memory"
**Solution:** 
- Close other applications
- Process data in smaller batches
- Use a lighter model (already using MiniLM which is lightweight)

## Performance Tips

1. **Embeddings are cached**: After first generation, subsequent runs are fast
2. **ChromaDB enables fast search**: Similarity search is optimized
3. **Batch processing**: Use `batch_matching.py` for processing multiple matches
4. **API caching**: API caches model and data on startup

## Next Steps

- Review the [DETAILED_ARCHITECTURE.md](DETAILED_ARCHITECTURE.md) for system design
- Check the [API Documentation](http://localhost:8000/docs) for all endpoints
- Explore the code in `src/` directory
- Run tests to verify everything works

## Support

For issues or questions:
1. Check the [README.md](../README.md)
2. Review the architecture document
3. Check logs in `logs/` directory
4. Run test suite to diagnose issues
