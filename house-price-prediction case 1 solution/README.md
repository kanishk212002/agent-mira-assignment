# House Price Prediction - End-to-End ML Project

A comprehensive machine learning solution for predicting house prices using advanced models (Random Forest, XGBoost, LightGBM) with a production-ready REST API.

## 🎯 Project Overview

This project implements an end-to-end machine learning pipeline that:
- Performs comprehensive Exploratory Data Analysis (EDA)
- Builds and compares multiple ML models with hyperparameter tuning
- Implements feature engineering and preprocessing pipelines
- Provides a REST API for real-time predictions
- Supports multi-core processing for efficiency

## 📁 Project Structure

```
house-price-prediction/
│
├── data/
│   ├── raw/                      # Place your raw data here
│   ├── processed/                # Processed data
│   └── splits/                   # Train/test/validation splits
│
├── notebooks/
│   └── 01_eda.ipynb             # Exploratory Data Analysis
│
├── src/
│   ├── config.py                 # Configuration parameters
│   ├── data/
│   │   ├── loader.py            # Data loading utilities
│   │   └── preprocessor.py      # Preprocessing pipeline
│   │
│   ├── models/
│   │   ├── train.py             # Model training
│   │   ├── evaluate.py          # Model evaluation
│   │   └── predict.py           # Prediction logic
│   │
│   └── api/
│       ├── app.py               # FastAPI application
│       └── schemas.py           # API request/response schemas
│
├── models/                       # Saved models and artifacts
│
├── scripts/
│   └── train_pipeline.py        # Complete training pipeline
│
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to the project directory
cd house-price-prediction

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Prepare Your Data

Place your data file in the `data/raw/` directory:
```
house-price-prediction/data/raw/Case Study 1 Data.xlsx
```

The data should contain the following columns:
- **Property ID**: Unique identifier
- **Location**: City/neighborhood
- **Size**: Square footage
- **Bedrooms**: Number of bedrooms
- **Bathrooms**: Number of bathrooms
- **Year Built**: Construction year
- **Condition**: Property condition (Poor, Fair, Good, New)
- **Type**: Property type (e.g., Single Family)
- **Date Sold**: Sale date (DD-MM-YYYY)
- **Price**: Sale price (target variable)

### 3. Run Exploratory Data Analysis (Optional but Recommended)

```bash
# Start Jupyter notebook
jupyter notebook

# Open notebooks/01_eda.ipynb and run all cells
```

### 4. Train Models

Run the complete training pipeline:

```bash
python scripts/train_pipeline.py
```

This will:
- ✅ Load and validate data
- ✅ Preprocess and engineer features
- ✅ Split data into train/validation/test sets
- ✅ Train multiple models (Random Forest, XGBoost, LightGBM)
- ✅ Perform hyperparameter tuning (optional)
- ✅ Evaluate and compare models
- ✅ Generate visualizations and reports
- ✅ Save the best model and preprocessor

### 5. Start the API

```bash
# Navigate to project root
cd house-price-prediction

# Start API with single worker (development)
uvicorn src.api.app:app --reload --host 0.0.0.0 --port 8000

# OR start with multiple workers for production
uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --workers 4
```

The API will be available at: `http://localhost:8000`

Interactive API documentation: `http://localhost:8000/docs`

## 📊 Features

### Data Preprocessing
- ✅ Automatic missing value imputation
- ✅ Outlier detection and handling
- ✅ Feature engineering (age, ratios, interactions)
- ✅ Categorical encoding (ordinal & one-hot)
- ✅ Feature scaling (StandardScaler/RobustScaler)

### Model Training
- ✅ Multiple algorithms: Random Forest, XGBoost, LightGBM
- ✅ Hyperparameter tuning (Grid/Random Search)
- ✅ Cross-validation
- ✅ Feature importance analysis
- ✅ Comprehensive evaluation metrics (RMSE, MAE, R², MAPE)

### API Endpoints

#### 1. Health Check
```bash
GET /health
```

#### 2. Model Information
```bash
GET /model_info
```

#### 3. Single Prediction
```bash
POST /predict

# Example request:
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

# Example response:
{
  "predicted_price": 525000,
  "confidence_interval": [500000, 550000],
  "price_per_sqft": 210,
  "model_version": "random_forest"
}
```

#### 4. Batch Prediction
```bash
POST /predict_batch

# Example request:
{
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
  "use_multiprocessing": true
}
```

## 🔧 Configuration

All configuration parameters are centralized in `src/config.py`:

- **Data paths**: Configure where data is stored
- **Feature engineering**: Enable/disable feature creation
- **Model parameters**: Set hyperparameters for each model
- **Multiprocessing**: Configure number of cores to use
- **API settings**: Host, port, workers

## 🧪 Testing the API

### Using cURL:
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "location": "CityA",
    "size": 2500,
    "bedrooms": 3,
    "bathrooms": 2,
    "year_built": 2010,
    "condition": "Good",
    "type": "Single Family",
    "date_sold": "15-01-2024"
  }'
```

### Using Python:
```python
import requests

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
print(response.json())
```

### Using the Interactive API Docs:
1. Navigate to `http://localhost:8000/docs`
2. Click on an endpoint (e.g., `/predict`)
3. Click "Try it out"
4. Enter your data
5. Click "Execute"

## 📈 Model Performance

After training, the pipeline will output:
- Model comparison table with RMSE, MAE, R², and MAPE
- Feature importance charts
- Prediction vs Actual plots
- Residual analysis plots

All results are saved in the `models/` directory.

## 🔄 Multi-Core Processing

The project supports parallel processing in multiple areas:

1. **Data Preprocessing**: Parallel feature engineering
2. **Model Training**: Using `n_jobs=-1` in sklearn models
3. **Hyperparameter Tuning**: Parallel cross-validation
4. **Batch Predictions**: ProcessPoolExecutor for API

Configure the number of cores in `src/config.py`:
```python
N_JOBS = -1  # Use all available cores
```

## 📦 Saved Artifacts

After training, you'll find these files in the `models/` directory:

- `best_model.pkl`: The trained best model
- `preprocessor.pkl`: Fitted preprocessing pipeline
- `model_metadata.json`: Model information and metrics
- `evaluation_results.json`: Detailed evaluation metrics
- `model_comparison.csv`: Comparison of all models
- `feature_importance.csv`: Feature importance scores

## 🐛 Troubleshooting

### Issue: Model not found when starting API
**Solution**: Make sure you've run `python scripts/train_pipeline.py` first to train and save the model.

### Issue: Data file not found
**Solution**: Ensure your data file is in `house-price-prediction/data/raw/` directory.

### Issue: Import errors
**Solution**: Make sure you're running scripts from the project root directory and have activated the virtual environment.

### Issue: API not accessible
**Solution**: Check if the port 8000 is available. You can change the port in `src/config.py` or when starting uvicorn.

## 📝 Next Steps

1. **Customize Models**: Modify hyperparameters in `src/config.py`
2. **Add Features**: Extend feature engineering in `src/data/preprocessor.py`
3. **Deploy**: Containerize with Docker or deploy to cloud platforms
4. **Monitor**: Add logging and monitoring for production use
5. **Improve**: Collect more data and retrain periodically

## 🤝 Contributing

Feel free to:
- Add new models
- Improve feature engineering
- Enhance the API
- Add more evaluation metrics
- Create visualization dashboards

## 📄 License

This project is provided as-is for educational and commercial use.

## 📧 Contact

For questions or issues, please create an issue in the repository.

---

**Happy Predicting! 🏠💰**
