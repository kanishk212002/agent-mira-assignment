# Step-by-Step Guide: How to Use This Project

## 🎯 Complete Workflow

Follow these steps to use the house price prediction system from start to finish.

---

## Step 1: Setup Environment

### 1.1 Install Python
Make sure you have Python 3.8 or higher installed.

### 1.2 Navigate to Project Directory
```bash
cd house-price-prediction
```

### 1.3 Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 1.4 Install Dependencies
```bash
pip install -r requirements.txt
```

---

## Step 2: Prepare Your Data

### 2.1 Copy Your Data
Place your Excel file in the `data/raw/` folder:
```
house-price-prediction/data/raw/Case Study 1 Data.xlsx
```

### 2.2 Verify Data Format
Your Excel file should have these columns:
- Property ID
- Location
- Size
- Bedrooms
- Bathrooms
- Year Built
- Condition
- Type
- Date Sold
- Price

---

## Step 3: Exploratory Data Analysis (Optional)

### 3.1 Start Jupyter Notebook
```bash
jupyter notebook
```

### 3.2 Open and Run EDA Notebook
1. Navigate to `notebooks/01_eda.ipynb`
2. Run all cells (Cell → Run All)
3. Review the visualizations and insights

This step helps you understand:
- Data distribution
- Missing values
- Correlations
- Outliers
- Feature relationships

---

## Step 4: Train Models

### 4.1 Run Training Pipeline
```bash
python scripts/train_pipeline.py
```

This will:
1. ✅ Load your data from `data/raw/`
2. ✅ Clean and preprocess the data
3. ✅ Create new features (age, ratios, etc.)
4. ✅ Split data into train/validation/test sets
5. ✅ Train 3 models: Random Forest, XGBoost, LightGBM
6. ✅ Perform hyperparameter tuning (if enabled)
7. ✅ Evaluate and compare all models
8. ✅ Generate visualizations
9. ✅ Save the best model

### 4.2 Review Results
The script will print:
- Model comparison metrics (RMSE, MAE, R², MAPE)
- Best model selection
- Feature importance
- Performance visualizations

All artifacts are saved in the `models/` folder.

**Expected Output:**
```
✓ Best Model: xgboost
✓ Test RMSE: 45,000.00
✓ Test MAE: 32,000.00
✓ Test R² Score: 0.8500
✓ Test MAPE: 8.50%
```

---

## Step 5: Start the API

### 5.1 Start API Server
```bash
# Development mode (auto-reload on code changes)
uvicorn src.api.app:app --reload --host 0.0.0.0 --port 8000

# OR Production mode (multiple workers for better performance)
uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --workers 4
```

### 5.2 Verify API is Running
Open your browser and go to:
- API Root: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc

You should see the API documentation interface.

---

## Step 6: Test the API

### Option A: Using Interactive Docs (Easiest)

1. Go to http://localhost:8000/docs
2. Click on `/predict` endpoint
3. Click "Try it out"
4. Enter sample data:
```json
{
  "location": "CityA",
  "size": 2500,
  "bedrooms": 3,
  "bathrooms": 2,
  "year_built": 2010,
  "condition": "Good",
  "type": "Single Family",
  "date_sold": "15-01-2024"
}
```
5. Click "Execute"
6. See the prediction result!

### Option B: Using Python Script

```bash
python scripts/test_api.py
```

This will test all endpoints automatically.

### Option C: Using Python Code

Create a test file `test_prediction.py`:

```python
import requests

# Single prediction
url = "http://localhost:8000/predict"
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

response = requests.post(url, json=data)
print("Prediction:", response.json())
```

Run it:
```bash
python test_prediction.py
```

### Option D: Using cURL

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d "{\"location\":\"CityA\",\"size\":2500,\"bedrooms\":3,\"bathrooms\":2,\"year_built\":2010,\"condition\":\"Good\",\"type\":\"Single Family\",\"date_sold\":\"15-01-2024\"}"
```

---

## Step 7: Make Predictions

### Single Property Prediction

```python
import requests

property_data = {
    "location": "CityB",
    "size": 3200,
    "bedrooms": 4,
    "bathrooms": 3,
    "year_built": 2015,
    "condition": "New",
    "type": "Single Family",
    "date_sold": "20-01-2024"
}

response = requests.post(
    "http://localhost:8000/predict",
    json=property_data
)

result = response.json()
print(f"Predicted Price: ${result['predicted_price']:,.0f}")
print(f"Confidence Interval: ${result['confidence_interval'][0]:,.0f} - ${result['confidence_interval'][1]:,.0f}")
print(f"Price per Sq Ft: ${result['price_per_sqft']:.2f}")
```

### Batch Prediction (Multiple Properties)

```python
import requests

batch_data = {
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
        }
    ],
    "use_multiprocessing": True
}

response = requests.post(
    "http://localhost:8000/predict_batch",
    json=batch_data
)

result = response.json()
print(f"Processed {result['total_properties']} properties in {result['processing_time']:.2f} seconds")
for i, pred in enumerate(result['predictions'], 1):
    print(f"Property {i}: ${pred['predicted_price']:,.0f}")
```

---

## Step 8: Customize and Improve

### 8.1 Adjust Configuration
Edit `src/config.py` to customize:
- Model parameters
- Feature engineering options
- Data preprocessing strategies
- Multiprocessing settings

### 8.2 Retrain with New Settings
```bash
python scripts/train_pipeline.py
```

### 8.3 Restart API
Stop the current API (Ctrl+C) and restart:
```bash
uvicorn src.api.app:app --reload
```

---

## Common Tasks

### Task: Check API Health
```bash
curl http://localhost:8000/health
```

### Task: Get Model Information
```bash
curl http://localhost:8000/model_info
```

### Task: View Saved Models
```bash
# Windows
dir models

# Linux/Mac
ls -la models/
```

### Task: View Training Results
Open these files in the `models/` folder:
- `model_comparison.csv` - Compare all models
- `feature_importance.csv` - See most important features
- `evaluation_results.json` - Detailed metrics

### Task: Stop the API
Press `Ctrl+C` in the terminal where API is running

---

## Troubleshooting

### Problem: "Data file not found"
**Solution:** Make sure your data file is in `data/raw/Case Study 1 Data.xlsx`

### Problem: "Model not loaded" when accessing API
**Solution:** Run training pipeline first: `python scripts/train_pipeline.py`

### Problem: "Port 8000 is already in use"
**Solution:** Either:
- Stop other process using port 8000
- Use different port: `uvicorn src.api.app:app --port 8001`

### Problem: Import errors
**Solution:** 
- Make sure virtual environment is activated
- Run from project root directory: `cd house-price-prediction`

### Problem: Module not found
**Solution:** Reinstall dependencies: `pip install -r requirements.txt`

---

## Summary of Commands

```bash
# 1. Setup
cd house-price-prediction
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# 2. EDA (optional)
jupyter notebook  # Open notebooks/01_eda.ipynb

# 3. Train models
python scripts/train_pipeline.py

# 4. Start API
uvicorn src.api.app:app --reload

# 5. Test API
python scripts/test_api.py

# 6. Stop API
# Press Ctrl+C
```

---

## Next Steps

1. ✅ **Collect more data** - More training data improves model accuracy
2. ✅ **Feature engineering** - Add domain-specific features
3. ✅ **Model tuning** - Experiment with different hyperparameters
4. ✅ **Deploy to cloud** - AWS, Azure, GCP, or Heroku
5. ✅ **Add monitoring** - Track predictions and model performance
6. ✅ **Create dashboard** - Visualize predictions in real-time

---

## Support

For questions or issues:
1. Check the `README.md` for detailed documentation
2. Review the code comments in source files
3. Check the interactive API docs at `/docs`

**Happy Predicting! 🏠💰**
