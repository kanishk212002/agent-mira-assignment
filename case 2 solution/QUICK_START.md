# Quick Start Guide

Get the Property Matching System running in 5 minutes!

## Prerequisites

- Python 3.10+ installed
- Excel file: `Case Study 2 Data.xlsx` ready

## Setup (5 steps)

### 1. Install Dependencies (1 min)

```bash
cd "case 2 solution"
pip install -r requirements.txt
```

### 2. Add Your Data (10 seconds)

Copy your Excel file to:
```
data/raw/Case Study 2 Data.xlsx
```

### 3. Generate Embeddings (2 min)

```bash
python scripts/generate_embeddings.py
```

Wait for completion message ✓

### 4. Start the UI (30 seconds)

```bash
streamlit run ui/app.py
```

Browser opens automatically at http://localhost:8501

### 5. Try It Out! (30 seconds)

- Select "Find Matches for Existing User"
- Choose User ID: 1
- Click "🔍 Find Matches"
- View results!

## That's It! 🎉

You now have a fully functional property matching system.

## What Can You Do?

### Option 1: Use the Web Interface
- Find matches for users in your dataset
- Calculate custom matches with your own inputs
- View detailed score breakdowns
- Explore visualizations

### Option 2: Use the API

Start API:
```bash
uvicorn src.api.app:app --reload
```

Try it:
```bash
curl "http://localhost:8000/api/v1/top-matches/1?top_n=5"
```

View docs: http://localhost:8000/docs

## Common Commands

```bash
# Start UI
streamlit run ui/app.py

# Start API
uvicorn src.api.app:app --reload

# Run tests
pytest

# Batch process all matches
python scripts/batch_matching.py

# Test system
python scripts/test_system.py
```

## Need Help?

- 📖 Full guide: [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md)
- 🏗️ Architecture: [DETAILED_ARCHITECTURE.md](DETAILED_ARCHITECTURE.md)
- 🔌 API docs: [docs/API_GUIDE.md](docs/API_GUIDE.md)
- 💬 Check logs: `logs/api.log`

## Next Steps

1. Explore different users and properties
2. Try custom matching with your own preferences
3. Check the API documentation
4. Review the architecture document
5. Run the test suite to understand the system

Enjoy! 🏠
