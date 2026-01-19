# System Architecture Diagram

## 🏗️ Complete End-to-End Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          HOUSE PRICE PREDICTION SYSTEM                       │
│                              (End-to-End ML Pipeline)                        │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│ LAYER 1: DATA INGESTION                                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  📁 Raw Data                      📊 Data Loader (loader.py)                │
│  ├─ Excel/CSV Files              ├─ File Format Detection                   │
│  ├─ Case Study 1 Data.xlsx       ├─ Data Validation                         │
│  └─ Property Information          ├─ Schema Verification                     │
│                                   └─ Initial Quality Check                   │
│                                                                              │
│  Columns: Property ID, Location, Size, Bedrooms, Bathrooms,                 │
│           Year Built, Condition, Type, Date Sold, Price                      │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│ LAYER 2: EXPLORATORY DATA ANALYSIS (EDA)                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  📓 EDA Notebook (01_eda.ipynb)                                             │
│  ├─ 📊 Univariate Analysis        ├─ 📈 Distribution Plots                 │
│  ├─ 📊 Bivariate Analysis         ├─ 🔗 Correlation Matrix                 │
│  ├─ 📊 Multivariate Analysis      ├─ 📉 Box Plots                          │
│  ├─ ⚠️  Missing Value Analysis    ├─ 🎯 Outlier Detection                  │
│  └─ 💡 Key Insights Generation    └─ 📋 Summary Statistics                 │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│ LAYER 3: DATA PREPROCESSING (preprocessor.py)                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  🧹 Data Cleaning                 🔧 Feature Engineering                    │
│  ├─ Remove Duplicates            ├─ Property_Age = 2025 - Year_Built        │
│  ├─ Handle Missing Values        ├─ Sale_Year, Sale_Month, Sale_Quarter     │
│  ├─ Outlier Treatment (IQR)      ├─ Size_Per_Bedroom                        │
│  └─ Type Conversion               ├─ Bedroom_Bathroom_Ratio                 │
│                                   ├─ Total_Rooms                             │
│  📝 Encoding                      └─ Interaction Features                    │
│  ├─ Ordinal (Condition)          ⚡ Parallel Processing                     │
│  └─ One-Hot (Location, Type)     ├─ joblib Parallel                         │
│                                   └─ Multi-core Support                      │
│  📏 Scaling                                                                  │
│  ├─ StandardScaler                                                          │
│  ├─ RobustScaler                                                            │
│  └─ MinMaxScaler                                                            │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│ LAYER 4: DATA SPLITTING                                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│     Training Set (70%)      Validation Set (10%)      Test Set (20%)        │
│     ├─ Model Training       ├─ Hyperparameter        ├─ Final Evaluation   │
│     └─ Feature Learning     └─ Tuning                └─ Performance Check   │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│ LAYER 5: MODEL TRAINING (train.py)                                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  🌲 Random Forest              🚀 XGBoost                🌟 LightGBM        │
│  ├─ n_estimators: 200         ├─ n_estimators: 200      ├─ n_estimators: 200│
│  ├─ max_depth: 20             ├─ max_depth: 10          ├─ max_depth: 10    │
│  ├─ n_jobs: -1                ├─ learning_rate: 0.1     ├─ learning_rate: 0.1│
│  └─ Parallel Trees            ├─ n_jobs: -1             ├─ n_jobs: -1        │
│                               └─ GPU Support            └─ Fast Training     │
│                                                                              │
│  🎛️ Hyperparameter Tuning (Optional)                                        │
│  ├─ GridSearchCV / RandomizedSearchCV                                       │
│  ├─ Cross-Validation (5-fold)                                               │
│  ├─ Parallel Search (n_jobs=-1)                                             │
│  └─ Best Parameters Selection                                               │
│                                                                              │
│  ⚡ Multi-Core Processing                                                    │
│  ├─ Use All CPU Cores (n_jobs=-1)                                           │
│  ├─ Parallel CV                                                             │
│  └─ Concurrent Training                                                     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│ LAYER 6: MODEL EVALUATION (evaluate.py)                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  📊 Metrics Calculation           📈 Visualizations                         │
│  ├─ RMSE                         ├─ Predicted vs Actual Plot                │
│  ├─ MAE                          ├─ Residual Plots                          │
│  ├─ R² Score                     ├─ Feature Importance Chart                │
│  ├─ MAPE                         ├─ Model Comparison Bar Chart              │
│  └─ Residual Analysis            └─ Error Distribution Histogram            │
│                                                                              │
│  🏆 Model Selection                                                          │
│  ├─ Compare All Models                                                      │
│  ├─ Select Best Based on RMSE                                               │
│  └─ Generate Comparison Table                                               │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│ LAYER 7: MODEL PERSISTENCE                                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  💾 Saved Artifacts (models/)                                               │
│  ├─ best_model.pkl               (Trained best model)                       │
│  ├─ preprocessor.pkl             (Fitted preprocessing pipeline)            │
│  ├─ model_metadata.json          (Model info & metrics)                     │
│  ├─ evaluation_results.json      (Detailed metrics)                         │
│  ├─ model_comparison.csv         (All models comparison)                    │
│  └─ feature_importance.csv       (Feature importance scores)                │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│ LAYER 8: PREDICTION SERVICE (predict.py)                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  🔮 HousePricePredictor                                                     │
│  ├─ Load Model & Preprocessor                                               │
│  ├─ Single Prediction                                                       │
│  │   ├─ Input: Property Features Dict                                       │
│  │   ├─ Preprocess Input                                                    │
│  │   ├─ Make Prediction                                                     │
│  │   └─ Output: Predicted Price + CI                                        │
│  │                                                                           │
│  └─ Batch Prediction                                                        │
│      ├─ Input: List of Properties                                           │
│      ├─ Parallel Processing (ProcessPoolExecutor)                           │
│      ├─ Multi-core Predictions                                              │
│      └─ Output: List of Predictions                                         │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│ LAYER 9: REST API (app.py + schemas.py)                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  🌐 FastAPI Application (app.py)                                            │
│                                                                              │
│  📍 API Endpoints:                                                           │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ GET  /                    → Root endpoint (API info)                │   │
│  │ GET  /health              → Health check                            │   │
│  │ GET  /model_info          → Model metadata                          │   │
│  │ POST /predict             → Single property prediction              │   │
│  │ POST /predict_batch       → Batch predictions (multiprocessing)     │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ✅ Request Validation (Pydantic Schemas)                                   │
│  ├─ PropertyFeatures          (Input validation)                            │
│  ├─ PredictionResponse        (Output format)                               │
│  ├─ BatchPredictionRequest    (Batch input)                                 │
│  └─ BatchPredictionResponse   (Batch output)                                │
│                                                                              │
│  📚 Automatic Documentation                                                  │
│  ├─ Swagger UI: /docs                                                       │
│  └─ ReDoc: /redoc                                                           │
│                                                                              │
│  ⚡ Multi-Worker Support                                                     │
│  ├─ Uvicorn ASGI Server                                                     │
│  ├─ Multiple Worker Processes                                               │
│  └─ Concurrent Request Handling                                             │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│ LAYER 10: CLIENT APPLICATIONS                                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  🌐 Web Browser              💻 Python Client          🔧 cURL/Postman      │
│  ├─ Interactive Docs         ├─ requests library      ├─ Command line      │
│  ├─ Swagger UI (/docs)       ├─ Custom scripts        ├─ API testing       │
│  └─ ReDoc (/redoc)           └─ Integration code      └─ Automation         │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘

═════════════════════════════════════════════════════════════════════════════
                           CROSS-CUTTING CONCERNS
═════════════════════════════════════════════════════════════════════════════

┌─────────────────────────────────────────────────────────────────────────────┐
│ ⚙️ CONFIGURATION MANAGEMENT (config.py)                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│  • Centralized Settings          • Model Parameters                         │
│  • Path Management              • API Configuration                         │
│  • Feature Engineering Flags    • Multiprocessing Settings                  │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│ ⚡ MULTI-CORE PROCESSING                                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│  • Data Preprocessing (joblib.Parallel)                                     │
│  • Model Training (n_jobs=-1)                                               │
│  • Hyperparameter Tuning (GridSearchCV parallel)                            │
│  • Batch Predictions (ProcessPoolExecutor)                                  │
│  • API Workers (Uvicorn --workers)                                          │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│ 📝 LOGGING & ERROR HANDLING                                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│  • Structured Logging            • Exception Handling                       │
│  • Operation Tracking            • User-Friendly Errors                     │
│  • Performance Monitoring        • API Error Responses                      │
└─────────────────────────────────────────────────────────────────────────────┘

═════════════════════════════════════════════════════════════════════════════
                              DATA FLOW DIAGRAM
═════════════════════════════════════════════════════════════════════════════

TRAINING FLOW:
━━━━━━━━━━━━━

Raw Data → Loader → EDA → Preprocessor → Feature Engineering → Split Data
                                                                    │
    ┌───────────────────────────────────────────────────────────────┘
    ↓
Train Set → [RF, XGBoost, LightGBM] → Cross-Validation → Hyperparameter Tuning
    ↓                                                             ↓
Validation Set ─────────────────────────────────────────────────→ Best Model
    ↓                                                                 ↓
Test Set → Evaluation → Metrics & Visualizations → Model Selection → Save

PREDICTION FLOW:
━━━━━━━━━━━━━━━

New Property Data → API Request → Validation → Load Preprocessor → Transform
                                                                        ↓
                                                                Load Model
                                                                        ↓
                                                              Make Prediction
                                                                        ↓
                                        API Response ← Format Output ← Result

═════════════════════════════════════════════════════════════════════════════
                            TECHNOLOGY STACK
═════════════════════════════════════════════════════════════════════════════

┌────────────────────────────────────────────────────────────────────────────┐
│ DATA PROCESSING    │  pandas, numpy, joblib                                │
│ MACHINE LEARNING   │  scikit-learn, xgboost, lightgbm                      │
│ VISUALIZATION      │  matplotlib, seaborn, plotly                          │
│ API FRAMEWORK      │  FastAPI, uvicorn, pydantic                           │
│ NOTEBOOKS          │  jupyter                                              │
│ UTILITIES          │  python-dotenv, pathlib                               │
└────────────────────────────────────────────────────────────────────────────┘

═════════════════════════════════════════════════════════════════════════════
                         DEPLOYMENT ARCHITECTURE
═════════════════════════════════════════════════════════════════════════════

┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│                          ┌─────────────────┐                                │
│                          │   Load Balancer  │                               │
│                          └────────┬─────────┘                               │
│                                   │                                          │
│              ┌────────────────────┼────────────────────┐                    │
│              │                    │                    │                    │
│         ┌────▼────┐         ┌────▼────┐         ┌────▼────┐               │
│         │ Worker 1│         │ Worker 2│         │ Worker 3│               │
│         │  (API)  │         │  (API)  │         │  (API)  │               │
│         └────┬────┘         └────┬────┘         └────┬────┘               │
│              │                    │                    │                    │
│              └────────────────────┼────────────────────┘                    │
│                                   │                                          │
│                          ┌────────▼─────────┐                               │
│                          │  Model Storage   │                               │
│                          │  (Shared Memory) │                               │
│                          └──────────────────┘                               │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘

═════════════════════════════════════════════════════════════════════════════
