# Property Matching System - Detailed Architecture

## Executive Summary

This document outlines a comprehensive architecture for a Property Matching System that matches properties with user preferences and calculates a **Match Score** for each user-property pair. The system processes structured data (budget, bedrooms, bathrooms) and unstructured qualitative descriptions using AI/ML techniques.

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture Components](#architecture-components)
3. [Data Architecture](#data-architecture)
4. [ML Pipeline Architecture](#ml-pipeline-architecture)
5. [Scoring Methodology](#scoring-methodology)
6. [API Architecture](#api-architecture)
7. [UI Architecture (Optional)](#ui-architecture-optional)
8. [Technology Stack](#technology-stack)
9. [Implementation Phases](#implementation-phases)
10. [Deployment Architecture](#deployment-architecture)

---

## 1. System Overview

### 1.1 Problem Context

**Inputs:**
- **User Preferences Dataset**: 25 users with budget, bedrooms, bathrooms, and qualitative descriptions
- **Property Characteristics Dataset**: 30 properties with price, bedrooms, bathrooms, living area, and qualitative descriptions

**Output:**
- Match Score (0-100) for each user-property pair indicating compatibility

### 1.2 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                            │
│           (Streamlit/Gradio - Optional Web UI)                   │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API LAYER (FastAPI)                         │
│              /match - Calculate Match Score                      │
│              /batch-match - Batch Processing                     │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   MATCHING ENGINE (Core Logic)                   │
│  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐ │
│  │ Numerical Scorer │  │ Text Similarity   │  │ Score Fusion  │ │
│  │                  │  │ Engine            │  │ Module        │ │
│  └──────────────────┘  └──────────────────┘  └───────────────┘ │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  DATA PROCESSING LAYER                           │
│  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐ │
│  │ Data Loader      │  │ Preprocessor     │  │ Feature       │ │
│  │                  │  │                  │  │ Extractor     │ │
│  └──────────────────┘  └──────────────────┘  └───────────────┘ │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                       DATA STORAGE                               │
│     Raw Data (Excel) → Processed Data (CSV/Parquet)              │
│     Embeddings Cache → Model Artifacts                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Architecture Components

### 2.1 Component Breakdown

#### **A. Data Processing Layer**
- **Data Loader**: Reads Excel files and converts to pandas DataFrames
- **Preprocessor**: Cleans, normalizes, and transforms data
- **Feature Extractor**: Extracts numerical and textual features

#### **B. Matching Engine**
- **Numerical Scorer**: Calculates compatibility for structured features
- **Text Similarity Engine**: Processes qualitative descriptions using NLP
- **Score Fusion Module**: Combines scores into final Match Score

#### **C. API Layer**
- **FastAPI Service**: Exposes REST endpoints
- **Request Validation**: Uses Pydantic schemas
- **Response Formatting**: Returns structured JSON responses

#### **D. UI Layer (Optional)**
- **Streamlit/Gradio Interface**: Real-time match score calculation
- **Input Forms**: User preference and property characteristic inputs
- **Visualization Dashboard**: Score display and comparisons

---

## 3. Data Architecture

### 3.1 Data Flow

```
Raw Excel Files
    ├── User Data (25 rows, 5 columns)
    └── Property Data (30 rows, 6 columns)
         │
         ▼
    Data Loader
         │
         ▼
    Preprocessing
         ├── Handle missing values
         ├── Normalize numerical features
         ├── Parse budget/price strings ($500k → 500000)
         └── Clean text descriptions
         │
         ▼
    Feature Engineering
         ├── Numerical Features (budget, bedrooms, bathrooms, area)
         └── Text Features (qualitative descriptions)
         │
         ▼
    Processed Datasets
         ├── users_processed.csv
         └── properties_processed.csv
```

### 3.2 Data Schema

#### User Preferences Schema
```python
{
    "user_id": int,
    "budget": float,              # Normalized budget in dollars
    "bedrooms": int,
    "bathrooms": int,
    "qualitative_description": str,
    "description_embedding": array  # 384-dim or 768-dim vector
}
```

#### Property Characteristics Schema
```python
{
    "property_id": int,
    "price": float,               # Normalized price in dollars
    "bedrooms": int,
    "bathrooms": int,
    "living_area": float,         # Square feet
    "qualitative_description": str,
    "description_embedding": array  # 384-dim or 768-dim vector
}
```

### 3.3 Data Preprocessing Steps

1. **Budget/Price Parsing**
   - Convert "$500k" → 500000
   - Convert "$1.2M" → 1200000
   
2. **Missing Value Handling**
   - Numerical: Impute with median
   - Categorical: Impute with mode
   - Text: Mark as "No description provided"

3. **Normalization**
   - Min-Max scaling for budget, price, living area
   - Standard scaling for comparison metrics

4. **Text Preprocessing**
   - Remove special characters
   - Lowercase conversion
   - Remove extra whitespaces
   - Preserve semantic meaning

---


## 4. ML Pipeline Architecture

### 4.1 Matching Algorithm Design

The system uses a **Hybrid Matching Approach** combining:
1. **Numerical Feature Matching** (40% weight)
2. **Semantic Text Matching** (60% weight)

```
+-----------------------------------------------------------------+
�                     ML PIPELINE ARCHITECTURE                     �
+-----------------------------------------------------------------+

Input: User Preferences + Property Characteristics
    �
    +-------------------------------------------------------------+
    �                              �                              �
    ?                              ?                              ?
+------------------+    +-------------------+       +---------------------+
� Numerical        �    � Text Embedding    �       � Budget/Price        �
� Features         �    � Generation        �       � Compatibility       �
�                  �    �                   �       �                     �
� - Bedrooms       �    � Model: sentence-  �       � Calculate budget    �
� - Bathrooms      �    � transformers      �       � alignment score     �
� - Living Area    �    � (all-MiniLM-L6)   �       �                     �
+------------------+    +-------------------+       +---------------------+
         �                        �                            �
         ?                        ?                            ?
+------------------+    +-------------------+       +---------------------+
� Feature          �    � Cosine Similarity �       � Budget Score        �
� Distance         �    � Calculation       �       �                     �
� Calculation      �    �                   �       � Score: 0-100        �
�                  �    � similarity =      �       � based on % match    �
� - Bedroom match  �    � cos(user_emb,     �       �                     �
� - Bathroom match �    �     prop_emb)     �       +---------------------+
� - Area score     �    �                   �                  �
+------------------+    +-------------------+                  �
         �                        �                            �
         +-----------------------------------------------------+
                      �
                      ?
           +---------------------+
           �   SCORE FUSION      �
           �                     �
           � Final Score =       �
           �   0.15 * bedroom    �
           � + 0.10 * bathroom   �
           � + 0.15 * budget     �
           � + 0.60 * semantic   �
           +---------------------+
                      �
                      ?
           +---------------------+
           �  Match Score        �
           �  (0-100)            �
           +---------------------+
```

### 4.2 Numerical Scoring Strategy

#### A. Bedroom Matching
```python
def bedroom_score(user_beds, property_beds):
    """
    Perfect match = 100
    �1 difference = 70
    �2 difference = 40
    >2 difference = 0
    """
    diff = abs(user_beds - property_beds)
    if diff == 0: return 100
    elif diff == 1: return 70
    elif diff == 2: return 40
    else: return 0
```

#### B. Bathroom Matching
```python
def bathroom_score(user_baths, property_baths):
    """
    Perfect match = 100
    �1 difference = 60
    >1 difference = 0
    """
    diff = abs(user_baths - property_baths)
    if diff == 0: return 100
    elif diff == 1: return 60
    else: return 0
```

#### C. Budget/Price Compatibility
```python
def budget_score(user_budget, property_price):
    """
    Within budget = 100
    10% over = 80
    20% over = 50
    30% over = 20
    >30% over = 0
    Under budget = Scaled based on how far under
    """
    ratio = property_price / user_budget
    
    if ratio <= 0.7:
        # Too cheap might indicate quality concerns
        return 60 + (ratio / 0.7) * 40
    elif ratio <= 1.0:
        # Within budget, perfect
        return 100
    elif ratio <= 1.1:
        return 80
    elif ratio <= 1.2:
        return 50
    elif ratio <= 1.3:
        return 20
    else:
        return 0
```

### 4.3 Semantic Text Matching Strategy

#### A. Embedding Model Selection

**Recommended: Sentence Transformers**
- Model: `all-MiniLM-L6-v2` or `all-mpnet-base-v2`
- Embedding Size: 384-dim (MiniLM) or 768-dim (MPNet)
- Speed: Fast inference (~0.05s per description)
- Quality: High semantic understanding

**Alternative: OpenAI Embeddings** (if budget allows)
- Model: `text-embedding-3-small` or `text-embedding-ada-002`
- Higher quality but requires API calls

#### B. Embedding Generation Pipeline

```python
Pipeline:
1. Load pre-trained sentence transformer
2. Generate embeddings for all user descriptions (batch)
3. Generate embeddings for all property descriptions (batch)
4. Cache embeddings for reuse
5. Calculate cosine similarity for each user-property pair
```

#### C. Semantic Similarity Calculation

```python
def semantic_score(user_embedding, property_embedding):
    """
    Cosine similarity ranges from -1 to 1
    Convert to 0-100 scale
    """
    similarity = cosine_similarity(user_embedding, property_embedding)
    # Convert from [-1, 1] to [0, 100]
    score = (similarity + 1) / 2 * 100
    return score
```

#### D. Advanced: Keyword Extraction & Matching

**Optional Enhancement:**
```
Extract key requirements from user descriptions:
- Location preferences (city, beach, suburban)
- Amenities (gym, pool, parking, garden)
- Style preferences (modern, cozy, eco-friendly)
- Special features (smart home, solar panels, balcony)

Match against property descriptions:
- Boost score if key requirements are present
- Apply penalties if critical requirements are missing
```

### 4.4 Feature Extraction from Text

**Using NLP Techniques:**

1. **Named Entity Recognition (NER)**
   - Extract locations, amenities, features
   
2. **Keyword Extraction**
   - TF-IDF or RAKE algorithm
   - Extract important terms from descriptions

3. **Sentiment Analysis** (Optional)
   - Understand emotional tone
   - Match preference intensity

Example Implementation:
```python
Features to Extract:
- Amenities: ["gym", "pool", "parking", "garden", "balcony"]
- Location: ["city", "beach", "suburban", "downtown"]
- Style: ["modern", "cozy", "luxury", "eco-friendly"]
- Special: ["smart home", "solar panels", "view", "fireplace"]
```

---

## 5. Scoring Methodology

### 5.1 Final Score Calculation

```python
class MatchScoreCalculator:
    def __init__(self):
        self.weights = {
            'bedroom': 0.15,
            'bathroom': 0.10,
            'budget': 0.15,
            'semantic': 0.60
        }
    
    def calculate_match_score(self, user, property):
        """
        Calculate final match score (0-100)
        """
        # Individual scores
        bedroom_score = self.bedroom_score(user.bedrooms, property.bedrooms)
        bathroom_score = self.bathroom_score(user.bathrooms, property.bathrooms)
        budget_score = self.budget_score(user.budget, property.price)
        semantic_score = self.semantic_similarity(
            user.description_embedding, 
            property.description_embedding
        )
        
        # Weighted combination
        final_score = (
            self.weights['bedroom'] * bedroom_score +
            self.weights['bathroom'] * bathroom_score +
            self.weights['budget'] * budget_score +
            self.weights['semantic'] * semantic_score
        )
        
        return final_score
```

### 5.2 Score Interpretation

```
90-100: Excellent Match - Highly recommended
80-89:  Very Good Match - Strong recommendation
70-79:  Good Match - Recommended with minor compromises
60-69:  Fair Match - Several compromises required
50-59:  Moderate Match - Significant compromises
0-49:   Poor Match - Not recommended
```

### 5.3 Ranking and Filtering

```python
For each user:
1. Calculate match scores for all 30 properties
2. Rank properties by score (descending)
3. Filter: Show only properties with score > 60
4. Return top N matches (default: top 5)
```

---


## 6. API Architecture

### 6.1 API Design (FastAPI)

```python
# Endpoint Structure

BASE_URL: http://localhost:8000

Endpoints:
1. POST /api/v1/match
   - Calculate match score for single user-property pair
   
2. POST /api/v1/batch-match
   - Calculate match scores for a user against all properties
   
3. GET /api/v1/top-matches/{user_id}
   - Get top N matches for a specific user
   
4. GET /api/v1/users
   - List all users
   
5. GET /api/v1/properties
   - List all properties
   
6. GET /api/v1/health
   - Health check endpoint
```

### 6.2 Request/Response Schemas

#### Single Match Request
```json
POST /api/v1/match
{
  "user": {
    "budget": 500000,
    "bedrooms": 3,
    "bathrooms": 2,
    "description": "I want a modern apartment in the city with a gym and pool."
  },
  "property": {
    "price": 480000,
    "bedrooms": 3,
    "bathrooms": 2,
    "living_area": 1800,
    "description": "Modern downtown condo with amenities including gym, pool, and parking."
  }
}
```

#### Single Match Response
```json
{
  "match_score": 87.5,
  "breakdown": {
    "bedroom_score": 100,
    "bathroom_score": 100,
    "budget_score": 100,
    "semantic_score": 82.3
  },
  "recommendation": "Very Good Match",
  "explanation": "Property meets all numerical requirements and has high semantic alignment with preferences."
}
```

#### Batch Match Request
```json
POST /api/v1/batch-match
{
  "user_id": 1
}
```

#### Batch Match Response
```json
{
  "user_id": 1,
  "total_properties": 30,
  "matches": [
    {
      "property_id": 15,
      "match_score": 92.3,
      "rank": 1,
      "recommendation": "Excellent Match"
    },
    {
      "property_id": 8,
      "match_score": 87.1,
      "rank": 2,
      "recommendation": "Very Good Match"
    }
    // ... top 10 matches
  ]
}
```

### 6.3 API Implementation Architecture

```
src/api/
+-- __init__.py
+-- app.py                 # FastAPI application setup
+-- routes/
�   +-- __init__.py
�   +-- match.py          # Match endpoints
�   +-- users.py          # User endpoints
�   +-- properties.py     # Property endpoints
+-- schemas/
�   +-- __init__.py
�   +-- request.py        # Pydantic request models
�   +-- response.py       # Pydantic response models
+-- dependencies.py        # Dependency injection
+-- middleware.py          # CORS, logging, etc.
```

---

## 7. UI Architecture (Optional)

### 7.1 Streamlit UI Design

```
+-----------------------------------------------------------------+
�              PROPERTY MATCHING SYSTEM                            �
+-----------------------------------------------------------------+

+-----------------------------------------------------------------+
�  SIDEBAR - User Input                                            �
�                                                                  �
�  Budget: [Slider: $100k - $1M]                                   �
�  Bedrooms: [Dropdown: 1-5]                                       �
�  Bathrooms: [Dropdown: 1-4]                                      �
�  Description: [Text Area]                                        �
�                                                                  �
�  [Calculate Match Scores] Button                                 �
+-----------------------------------------------------------------+

+-----------------------------------------------------------------+
�  MAIN PANEL - Results                                            �
�                                                                  �
�  +---------------------------------------------------------+    �
�  �  Top Matches                                             �    �
�  �                                                          �    �
�  �  1. Property #15 - Match Score: 92.3%                    �    �
�  �     [Progress Bar ������������������] Excellent Match    �    �
�  �     Price: $480k | 3BR, 2BA | 1800 sqft                 �    �
�  �     [View Details] [Compare]                             �    �
�  �                                                          �    �
�  �  2. Property #8 - Match Score: 87.1%                     �    �
�  �     [Progress Bar ������������������] Very Good Match    �    �
�  �     Price: $510k | 3BR, 2BA | 2000 sqft                 �    �
�  �     [View Details] [Compare]                             �    �
�  +---------------------------------------------------------+    �
�                                                                  �
�  +---------------------------------------------------------+    �
�  �  Score Breakdown (for selected property)                 �    �
�  �                                                          �    �
�  �  [Bar Chart]                                             �    �
�  �  Bedroom Match:  �������������������� 100               �    �
�  �  Bathroom Match: �������������������� 100               �    �
�  �  Budget Match:   �������������������� 100               �    �
�  �  Semantic Match: �������������������� 82.3              �    �
�  +---------------------------------------------------------+    �
�                                                                  �
�  +---------------------------------------------------------+    �
�  �  Match Score Distribution (Heatmap)                      �    �
�  �                                                          �    �
�  �  [Heatmap showing scores for all properties]             �    �
�  +---------------------------------------------------------+    �
+-----------------------------------------------------------------+
```

### 7.2 UI Component Structure

```
app.py (Streamlit)
+-- Header/Title
+-- Sidebar
�   +-- User Input Form
�   �   +-- Budget Slider
�   �   +-- Bedroom Selector
�   �   +-- Bathroom Selector
�   �   +-- Description Text Area
�   +-- Calculate Button
+-- Main Panel
�   +-- Top Matches Section
�   �   +-- Property Cards (top 5-10)
�   +-- Score Breakdown Section
�   �   +-- Bar Chart
�   +-- Visualization Section
�   �   +-- Heatmap
�   �   +-- Scatter Plot
�   +-- Comparison Section
�       +-- Side-by-side comparison
+-- Footer
```

### 7.3 Alternative: Gradio Interface

```python
# Simpler interface using Gradio

Interface Elements:
1. Input Panel:
   - Budget slider
   - Bedroom dropdown
   - Bathroom dropdown
   - Description textbox

2. Output Panel:
   - Match score display
   - Top 5 properties table
   - Score breakdown chart
   
3. Examples:
   - Pre-filled example scenarios
```

---

## 8. Technology Stack

### 8.1 Core Technologies

#### **Data Processing**
- **pandas**: Data manipulation and preprocessing
- **numpy**: Numerical computations
- **openpyxl**: Excel file reading

#### **Machine Learning / NLP**
- **sentence-transformers**: Text embeddings
  - Model: `all-MiniLM-L6-v2` (fast, lightweight)
  - Model: `all-mpnet-base-v2` (higher quality)
- **scikit-learn**: Cosine similarity, normalization
- **transformers** (HuggingFace): Optional for advanced NLP

#### **API Framework**
- **FastAPI**: REST API development
- **Pydantic**: Request/response validation
- **uvicorn**: ASGI server

#### **UI Framework (Optional)**
- **Streamlit**: Rapid UI development
- **Gradio**: Alternative simple UI
- **Plotly**: Interactive visualizations
- **Matplotlib/Seaborn**: Static visualizations

#### **Utilities**
- **python-dotenv**: Configuration management
- **loguru**: Enhanced logging
- **pytest**: Unit testing

### 8.2 Recommended Package Versions

```txt
# requirements.txt
pandas==2.1.4
numpy==1.26.2
openpyxl==3.1.2
sentence-transformers==2.2.2
scikit-learn==1.3.2
fastapi==0.108.0
uvicorn==0.25.0
pydantic==2.5.3
streamlit==1.29.0
plotly==5.18.0
python-dotenv==1.0.0
loguru==0.7.2
pytest==7.4.3
```

### 8.3 Development vs Production Stack

#### Development
```
- SQLite for data storage (if needed)
- Local file-based caching
- Debug logging enabled
- Hot reload enabled
```

#### Production
```
- PostgreSQL for data storage
- Redis for caching embeddings
- Structured JSON logging
- Docker containerization
- Load balancing (nginx)
```

---


## 9. Implementation Phases

### Phase 1: Data Processing & Exploration (Week 1)

**Objectives:**
- Load and explore datasets
- Understand data distributions
- Implement preprocessing pipeline

**Tasks:**
1. **Data Loading**
   - Create Excel reader utility
   - Load User Data and Property Data
   - Convert to pandas DataFrames

2. **Exploratory Data Analysis (EDA)**
   - Analyze budget/price distributions
   - Understand bedroom/bathroom patterns
   - Analyze text description characteristics
   - Identify missing values and outliers

3. **Data Preprocessing**
   - Parse budget strings ($500k ? 500000)
   - Handle missing values
   - Normalize numerical features
   - Clean text descriptions

**Deliverables:**
- `data/raw/` - Original Excel files
- `data/processed/` - Cleaned CSV files
- `notebooks/01_eda.ipynb` - EDA notebook
- `src/data/loader.py` - Data loading module
- `src/data/preprocessor.py` - Preprocessing module

---

### Phase 2: ML Model Development (Week 2)

**Objectives:**
- Implement matching algorithm
- Develop scoring methodology
- Generate embeddings

**Tasks:**
1. **Numerical Scoring**
   - Implement bedroom matching logic
   - Implement bathroom matching logic
   - Implement budget compatibility scoring
   - Test with sample data

2. **Text Embedding Generation**
   - Select sentence transformer model
   - Generate embeddings for user descriptions
   - Generate embeddings for property descriptions
   - Cache embeddings for efficiency

3. **Semantic Similarity**
   - Implement cosine similarity calculation
   - Convert similarity to 0-100 scale
   - Validate with example pairs

4. **Score Fusion**
   - Implement weighted scoring algorithm
   - Test different weight combinations
   - Validate final scores

**Deliverables:**
- `src/models/embeddings.py` - Embedding generation
- `src/models/scorer.py` - Scoring algorithms
- `src/models/matcher.py` - Main matching engine
- `notebooks/02_model_development.ipynb` - Model development notebook
- `data/embeddings/` - Cached embeddings

---

### Phase 3: API Development (Week 3)

**Objectives:**
- Build REST API
- Implement endpoints
- Add validation and error handling

**Tasks:**
1. **FastAPI Setup**
   - Initialize FastAPI application
   - Configure CORS and middleware
   - Set up logging

2. **Schema Definition**
   - Define Pydantic models for requests
   - Define Pydantic models for responses
   - Add validation rules

3. **Endpoint Implementation**
   - `/api/v1/match` - Single match
   - `/api/v1/batch-match` - Batch matching
   - `/api/v1/top-matches/{user_id}` - Top matches
   - `/api/v1/users` - List users
   - `/api/v1/properties` - List properties
   - `/api/v1/health` - Health check

4. **Testing**
   - Write unit tests for each endpoint
   - Create integration tests
   - Test error scenarios

**Deliverables:**
- `src/api/app.py` - FastAPI application
- `src/api/routes/` - Endpoint implementations
- `src/api/schemas/` - Pydantic schemas
- `tests/test_api.py` - API tests
- `docs/api_documentation.md` - API docs

---

### Phase 4: UI Development (Week 4) - OPTIONAL

**Objectives:**
- Create user interface
- Implement visualizations
- Enable real-time matching

**Tasks:**
1. **Streamlit App Structure**
   - Create app layout
   - Implement sidebar input form
   - Design main results panel

2. **Input Components**
   - Budget slider
   - Bedroom/bathroom selectors
   - Description text area
   - Calculate button

3. **Output Components**
   - Top matches display
   - Score breakdown chart
   - Match score heatmap
   - Property comparison view

4. **Visualizations**
   - Bar charts for score breakdown
   - Heatmaps for all matches
   - Scatter plots for budget vs score
   - Progress bars for match scores

**Deliverables:**
- `ui/app.py` - Streamlit application
- `ui/components/` - Reusable UI components
- `ui/utils/` - UI helper functions

---

### Phase 5: Testing & Validation (Week 5)

**Objectives:**
- Comprehensive testing
- Validate results
- Performance optimization

**Tasks:**
1. **Unit Testing**
   - Test data processing functions
   - Test scoring algorithms
   - Test API endpoints
   - Achieve >80% code coverage

2. **Integration Testing**
   - Test end-to-end workflows
   - Test API with UI
   - Test edge cases

3. **Validation**
   - Manual review of top matches
   - Validate scores make intuitive sense
   - Cross-validate with domain experts

4. **Performance Testing**
   - Measure inference time
   - Optimize embedding generation
   - Implement caching strategies
   - Load testing for API

**Deliverables:**
- `tests/` - Comprehensive test suite
- `docs/validation_report.md` - Validation results
- `docs/performance_metrics.md` - Performance analysis

---

### Phase 6: Documentation & Presentation (Week 6)

**Objectives:**
- Complete documentation
- Create presentation
- Prepare demo

**Tasks:**
1. **Code Documentation**
   - Add docstrings to all functions
   - Create README files
   - Document configuration options
   - Create setup instructions

2. **Presentation Creation**
   - Problem statement slide
   - Methodology explanation
   - Architecture diagrams
   - Results and visualizations
   - Challenges and solutions
   - Demo video/screenshots

3. **Final Polish**
   - Code cleanup
   - Remove debug code
   - Optimize imports
   - Format code consistently

**Deliverables:**
- `README.md` - Project overview
- `docs/` - Complete documentation
- `presentation.pdf` - Slide deck (5-10 slides)
- `demo/` - Demo video or screenshots

---

## 10. Deployment Architecture

### 10.1 Local Development Setup

```
Project Structure:
property-matching-system/
+-- data/
�   +-- raw/              # Original Excel files
�   +-- processed/        # Cleaned CSV files
�   +-- embeddings/       # Cached embeddings
+-- src/
�   +-- data/            # Data processing modules
�   +-- models/          # ML models and scoring
�   +-- api/             # FastAPI application
�   +-- config.py        # Configuration
+-- ui/                  # Streamlit UI (optional)
+-- tests/               # Test suite
+-- notebooks/           # Jupyter notebooks
+-- docs/                # Documentation
+-- requirements.txt     # Python dependencies
+-- README.md           # Project overview
```

### 10.2 Docker Deployment

```dockerfile
# Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download sentence transformer model
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "src.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    environment:
      - ENV=production
      - LOG_LEVEL=info
    
  ui:
    build:
      context: .
      dockerfile: Dockerfile.ui
    ports:
      - "8501:8501"
    depends_on:
      - api
    environment:
      - API_URL=http://api:8000
```

### 10.3 Cloud Deployment Options

#### Option 1: AWS Deployment
```
Architecture:
- EC2/ECS for API hosting
- S3 for data storage
- CloudFront for CDN
- Route53 for DNS
- CloudWatch for monitoring

Estimated Cost: $50-100/month
```

#### Option 2: Azure Deployment
```
Architecture:
- Azure App Service for API
- Azure Blob Storage for data
- Azure Front Door for CDN
- Application Insights for monitoring

Estimated Cost: $50-100/month
```

#### Option 3: Google Cloud Deployment
```
Architecture:
- Cloud Run for API (serverless)
- Cloud Storage for data
- Cloud CDN
- Cloud Monitoring

Estimated Cost: $30-80/month (serverless)
```

### 10.4 Production Considerations

#### A. Performance Optimization
```
1. Caching Strategy:
   - Cache embeddings in Redis
   - Cache frequent match results
   - Implement LRU cache for predictions

2. Batch Processing:
   - Generate all embeddings upfront
   - Store in efficient format (numpy/pickle)
   - Load once at startup

3. Model Optimization:
   - Use quantized models for faster inference
   - Consider ONNX runtime for production
   - Implement request batching
```

#### B. Security
```
1. API Security:
   - Add API key authentication
   - Implement rate limiting
   - Enable HTTPS/TLS
   - Input validation and sanitization

2. Data Security:
   - Encrypt sensitive data at rest
   - Use environment variables for secrets
   - Regular security audits
```

#### C. Monitoring & Logging
```
1. Metrics to Track:
   - API response times
   - Request volume
   - Error rates
   - Model inference time
   - Cache hit rates

2. Logging:
   - Structured JSON logging
   - Log aggregation (ELK/CloudWatch)
   - Error tracking (Sentry)
   - Performance monitoring (New Relic/DataDog)
```

#### D. Scalability
```
1. Horizontal Scaling:
   - Load balancer (nginx/AWS ALB)
   - Multiple API instances
   - Auto-scaling based on load

2. Database Scaling:
   - Read replicas for data access
   - Caching layer (Redis/Memcached)
   - Connection pooling
```

---

## 11. Project Directory Structure

```
property-matching-system/
�
+-- data/
�   +-- raw/
�   �   +-- User Data.xlsx
�   �   +-- Property Data.xlsx
�   +-- processed/
�   �   +-- users_processed.csv
�   �   +-- properties_processed.csv
�   +-- embeddings/
�       +-- user_embeddings.npy
�       +-- property_embeddings.npy
�
+-- src/
�   +-- __init__.py
�   +-- config.py
�   �
�   +-- data/
�   �   +-- __init__.py
�   �   +-- loader.py          # Excel/CSV loading
�   �   +-- preprocessor.py    # Data cleaning & normalization
�   �
�   +-- models/
�   �   +-- __init__.py
�   �   +-- embeddings.py      # Text embedding generation
�   �   +-- scorer.py          # Scoring algorithms
�   �   +-- matcher.py         # Main matching engine
�   �
�   +-- api/
�   �   +-- __init__.py
�   �   +-- app.py             # FastAPI application
�   �   +-- routes/
�   �   �   +-- __init__.py
�   �   �   +-- match.py
�   �   �   +-- users.py
�   �   �   +-- properties.py
�   �   +-- schemas/
�   �   �   +-- __init__.py
�   �   �   +-- request.py
�   �   �   +-- response.py
�   �   +-- dependencies.py
�   �   +-- middleware.py
�   �
�   +-- utils/
�       +-- __init__.py
�       +-- logging.py
�       +-- validators.py
�
+-- ui/                        # Optional Streamlit UI
�   +-- app.py
�   +-- components/
�   �   +-- __init__.py
�   �   +-- input_form.py
�   �   +-- results_display.py
�   �   +-- visualizations.py
�   +-- utils/
�       +-- __init__.py
�       +-- api_client.py
�
+-- tests/
�   +-- __init__.py
�   +-- test_data_processing.py
�   +-- test_scoring.py
�   +-- test_api.py
�   +-- test_integration.py
�
+-- notebooks/
�   +-- 01_eda.ipynb
�   +-- 02_model_development.ipynb
�   +-- 03_results_analysis.ipynb
�
+-- docs/
�   +-- ARCHITECTURE.md
�   +-- API_DOCUMENTATION.md
�   +-- SETUP_GUIDE.md
�   +-- USER_GUIDE.md
�
+-- scripts/
�   +-- generate_embeddings.py
�   +-- batch_matching.py
�   +-- evaluate_results.py
�
+-- .env.example
+-- .gitignore
+-- Dockerfile
+-- docker-compose.yml
+-- requirements.txt
+-- setup.py
+-- README.md
```

---

## 12. Key Implementation Details

### 12.1 Configuration Management

```python
# src/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Data paths
    RAW_DATA_PATH: str = "data/raw"
    PROCESSED_DATA_PATH: str = "data/processed"
    EMBEDDINGS_PATH: str = "data/embeddings"
    
    # Model settings
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIM: int = 384
    
    # Scoring weights
    WEIGHT_BEDROOM: float = 0.15
    WEIGHT_BATHROOM: float = 0.10
    WEIGHT_BUDGET: float = 0.15
    WEIGHT_SEMANTIC: float = 0.60
    
    # API settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    
    # Caching
    ENABLE_CACHE: bool = True
    CACHE_TTL: int = 3600
    
    class Config:
        env_file = ".env"

settings = Settings()
```

### 12.2 Core Matching Logic

```python
# src/models/matcher.py
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class PropertyMatcher:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.weights = {
            'bedroom': 0.15,
            'bathroom': 0.10,
            'budget': 0.15,
            'semantic': 0.60
        }
    
    def calculate_match_score(self, user, property):
        """Calculate comprehensive match score"""
        scores = {
            'bedroom': self._bedroom_score(user['bedrooms'], property['bedrooms']),
            'bathroom': self._bathroom_score(user['bathrooms'], property['bathrooms']),
            'budget': self._budget_score(user['budget'], property['price']),
            'semantic': self._semantic_score(
                user['description'], 
                property['description']
            )
        }
        
        # Weighted combination
        final_score = sum(
            self.weights[key] * scores[key] 
            for key in scores.keys()
        )
        
        return {
            'match_score': round(final_score, 2),
            'breakdown': scores,
            'recommendation': self._get_recommendation(final_score)
        }
    
    def _bedroom_score(self, user_beds, prop_beds):
        diff = abs(user_beds - prop_beds)
        if diff == 0: return 100
        elif diff == 1: return 70
        elif diff == 2: return 40
        else: return 0
    
    def _bathroom_score(self, user_baths, prop_baths):
        diff = abs(user_baths - prop_baths)
        if diff == 0: return 100
        elif diff == 1: return 60
        else: return 0
    
    def _budget_score(self, budget, price):
        ratio = price / budget
        if ratio <= 0.7: return 60 + (ratio / 0.7) * 40
        elif ratio <= 1.0: return 100
        elif ratio <= 1.1: return 80
        elif ratio <= 1.2: return 50
        elif ratio <= 1.3: return 20
        else: return 0
    
    def _semantic_score(self, user_desc, prop_desc):
        user_emb = self.model.encode([user_desc])
        prop_emb = self.model.encode([prop_desc])
        similarity = cosine_similarity(user_emb, prop_emb)[0][0]
        return ((similarity + 1) / 2) * 100
    
    def _get_recommendation(self, score):
        if score >= 90: return "Excellent Match"
        elif score >= 80: return "Very Good Match"
        elif score >= 70: return "Good Match"
        elif score >= 60: return "Fair Match"
        elif score >= 50: return "Moderate Match"
        else: return "Poor Match"
```

---

## 13. Evaluation & Validation Strategy

### 13.1 Validation Metrics

```
1. Score Distribution Analysis:
   - Ensure scores span full 0-100 range
   - Check for clustering at extremes
   - Validate score variance

2. Manual Validation:
   - Review top 10 matches for each user
   - Verify matches make intuitive sense
   - Check for obvious mismatches in top results

3. Component Testing:
   - Test each scoring component independently
   - Verify numerical scores are correct
   - Validate semantic similarity calculations

4. Edge Case Testing:
   - Users with extreme budgets
   - Properties with unusual characteristics
   - Missing or incomplete descriptions
```

### 13.2 Sample Validation Cases

```
Test Case 1: Perfect Match
User: $500k, 3BR, 2BA, "Modern city apartment with gym"
Property: $495k, 3BR, 2BA, "Modern downtown condo with fitness center"
Expected Score: 85-95

Test Case 2: Budget Mismatch
User: $300k, 2BR, 1BA, "Cozy home"
Property: $800k, 5BR, 3BA, "Luxury estate"
Expected Score: 0-20

Test Case 3: Partial Match
User: $500k, 3BR, 2BA, "Beachfront property"
Property: $520k, 3BR, 2BA, "Mountain cabin retreat"
Expected Score: 50-70 (good numerical, poor semantic)
```

---

## 14. Future Enhancements

### 14.1 Short-term Improvements (1-3 months)

1. **Advanced Text Processing**
   - Implement keyword extraction
   - Add amenity recognition
   - Location-based filtering

2. **User Feedback Loop**
   - Collect user ratings on matches
   - Adjust weights based on feedback
   - Personalized scoring models

3. **Visualization Enhancements**
   - Interactive dashboards
   - Comparison tools
   - Property details view

### 14.2 Long-term Enhancements (3-6 months)

1. **Machine Learning Improvements**
   - Train custom embedding model
   - Implement learning-to-rank
   - Use LLMs for advanced matching

2. **Feature Expansion**
   - Add image analysis
   - Include location data (maps)
   - Neighborhood scoring

3. **Scalability**
   - Support for millions of properties
   - Real-time updates
   - Multi-tenant support

---

## 15. Conclusion

This architecture provides a comprehensive, production-ready solution for property matching with user preferences. The system balances:

- **Accuracy**: Hybrid approach combining numerical and semantic matching
- **Performance**: Efficient embedding generation and caching
- **Scalability**: Modular design supporting growth
- **Usability**: Clean API and optional intuitive UI
- **Maintainability**: Well-structured codebase with comprehensive testing

The modular architecture allows for incremental development and easy integration of future enhancements while maintaining code quality and performance.

---

## Appendix: Additional Resources

### A. Recommended Reading
- Sentence Transformers Documentation: https://www.sbert.net/
- FastAPI Best Practices: https://fastapi.tiangolo.com/
- Streamlit Documentation: https://docs.streamlit.io/

### B. Alternative Approaches
1. **Collaborative Filtering**: Use user behavior data if available
2. **Content-Based Filtering**: Pure NLP approach without numerical features
3. **Hybrid Recommender Systems**: Combine multiple techniques

### C. Tools & Libraries
- **Weights & Biases**: Experiment tracking
- **MLflow**: Model versioning
- **DVC**: Data version control
- **Pytest**: Testing framework

---

**Document Version**: 1.0  
**Last Updated**: January 2026  
**Author**: AI Architecture Team  

