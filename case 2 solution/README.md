# Property Matching System - Case Study 2

A comprehensive AI-powered property matching system that calculates match scores between user preferences and property characteristics using hybrid scoring (numerical + semantic NLP).

## 🎯 Features

- **Hybrid Matching Algorithm**: Combines numerical features (40%) and semantic text analysis (60%)
- **Sentence Transformers**: Uses `paraphrase-MiniLM-L6-v2` for semantic understanding
- **ChromaDB Integration**: Efficient vector storage and similarity search
- **REST API**: FastAPI-based endpoints for programmatic access
- **Interactive UI**: Streamlit web interface for real-time matching
- **Production Ready**: Docker support, comprehensive testing, monitoring

## 📊 Architecture

```
User Preferences + Property Characteristics
           ↓
    Data Processing
           ↓
    Feature Extraction (Numerical + Text)
           ↓
    Embedding Generation (Sentence Transformers)
           ↓
    ChromaDB Storage
           ↓
    Hybrid Scoring Engine
           ↓
    Match Score (0-100)
```

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Clone and navigate to project
cd "case 2 solution"

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
```

### 2. Prepare Data

Place your Excel files in `data/raw/`:
- `User Data.xlsx`
- `Property Data.xlsx`

### 3. Process Data and Generate Embeddings

```bash
python scripts/generate_embeddings.py
```

### 4. Run API Server

```bash
uvicorn src.api.app:app --reload --host 0.0.0.0 --port 8000
```

API will be available at: http://localhost:8000
API Docs: http://localhost:8000/docs

### 5. Run Streamlit UI

```bash
streamlit run ui/app.py
```

UI will be available at: http://localhost:8501

## 📁 Project Structure

```
case 2 solution/
├── data/
│   ├── raw/              # Original Excel files
│   ├── processed/        # Cleaned CSV files
│   ├── chromadb/         # ChromaDB vector storage
│   └── embeddings/       # Cached embeddings
├── src/
│   ├── data/            # Data processing modules
│   ├── models/          # ML models and scoring
│   ├── api/             # FastAPI application
│   └── config.py        # Configuration
├── ui/                  # Streamlit UI
├── scripts/             # Utility scripts
├── tests/               # Test suite
├── notebooks/           # Jupyter notebooks
├── requirements.txt
└── README.md
```

## 🔧 API Usage

### Calculate Match Score

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/match",
    json={
        "user": {
            "budget": 500000,
            "bedrooms": 3,
            "bathrooms": 2,
            "description": "Modern apartment with gym and pool"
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

### Get Top Matches for User

```python
response = requests.get("http://localhost:8000/api/v1/top-matches/1?top_n=5")
matches = response.json()
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_scoring.py -v
```

## 📈 Scoring Methodology

### Final Score Formula

```
Match Score = 0.15 × Bedroom Score 
            + 0.10 × Bathroom Score 
            + 0.15 × Budget Score 
            + 0.60 × Semantic Score
```

### Score Interpretation

- **90-100**: Excellent Match - Highly recommended
- **80-89**: Very Good Match - Strong recommendation
- **70-79**: Good Match - Recommended with minor compromises
- **60-69**: Fair Match - Several compromises required
- **50-59**: Moderate Match - Significant compromises
- **0-49**: Poor Match - Not recommended

## 🐳 Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up --build

# API: http://localhost:8000
# UI: http://localhost:8501
```

## 📚 Documentation

- [Detailed Architecture](DETAILED_ARCHITECTURE.md)
- [API Documentation](http://localhost:8000/docs)
- [Setup Guide](docs/SETUP_GUIDE.md)

## 🔍 Data Schema

### User Preferences
- `user_id`: Unique identifier
- `budget`: Budget in dollars
- `bedrooms`: Number of bedrooms
- `bathrooms`: Number of bathrooms
- `qualitative_description`: Text description of preferences

### Property Characteristics
- `property_id`: Unique identifier
- `price`: Price in dollars
- `bedrooms`: Number of bedrooms
- `bathrooms`: Number of bathrooms
- `living_area`: Square footage
- `qualitative_description`: Text description of property

## 🤝 Contributing

1. Follow PEP 8 style guide
2. Add tests for new features
3. Update documentation
4. Run tests before committing

## 📝 License

This project is for educational purposes as part of a data science case study.

## 👥 Authors

Agent Mira - Data Science Case Study 2
