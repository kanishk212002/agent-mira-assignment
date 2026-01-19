# Quick Start Guide - 5 Minutes Setup ⚡

## Prerequisites
✅ Python 3.8 or higher installed  
✅ Your data file ready (Excel or CSV)

---

## Step 1: Install Dependencies (1 minute)
```bash
cd house-price-prediction
pip install -r requirements.txt
```

---

## Step 2: Place Your Data (30 seconds)
Copy your data file to:
```
house-price-prediction/data/raw/Case Study 1 Data.xlsx
```

---

## Step 3: Train Models (2-5 minutes)
```bash
python scripts/train_pipeline.py
```

Wait for training to complete. You'll see:
- ✓ Data loaded and preprocessed
- ✓ Models trained (Random Forest, XGBoost, LightGBM)
- ✓ Best model selected and saved
- ✓ Evaluation metrics displayed

---

## Step 4: Start API (30 seconds)
```bash
uvicorn src.api.app:app --reload
```

API is now running at: **http://localhost:8000**

---

## Step 5: Test It! (1 minute)

### Option 1: Interactive Docs (Easiest)
1. Open: http://localhost:8000/docs
2. Click `/predict`
3. Click "Try it out"
4. Enter data and click "Execute"

### Option 2: Run Test Script
```bash
# In a new terminal
python scripts/test_api.py
```

### Option 3: Python Code
```python
import requests

response = requests.post(
    "http://localhost:8000/predict",
    json={
        "location": "CityA",
        "size": 2500,
        "bedrooms": 3,
        "bathrooms": 2,
        "year_built": 2010,
        "condition": "Good",
        "type": "Single Family",
        "date_sold": "15-01-2024"
    }
)

print(response.json())
```

---

## That's It! 🎉

Your ML system is ready for predictions!

### API Endpoints:
- 📊 **GET** `/health` - Check API status
- ℹ️ **GET** `/model_info` - Model information
- 🏠 **POST** `/predict` - Single prediction
- 📦 **POST** `/predict_batch` - Batch predictions

### What You Get:
✅ Trained ML models (Random Forest, XGBoost, LightGBM)  
✅ Automatic feature engineering  
✅ Multi-core processing support  
✅ REST API for predictions  
✅ Confidence intervals  
✅ Feature importance analysis  

---

## Next Steps

📖 **Detailed Guide**: See `HOW_TO_USE.md`  
📚 **Full Documentation**: See `README.md`  
📊 **EDA Notebook**: Open `notebooks/01_eda.ipynb`  

---

## Common Issues

**"Data file not found"**  
→ Put your file in `data/raw/Case Study 1 Data.xlsx`

**"Model not loaded" in API**  
→ Run `python scripts/train_pipeline.py` first

**Port 8000 in use**  
→ Use: `uvicorn src.api.app:app --port 8001`

---

**Questions?** Check `README.md` or `HOW_TO_USE.md`

**Happy Predicting! 🚀**
