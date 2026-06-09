# Customer Demand Forecasting Engine

## Project Overview

A production-grade demand forecasting system that leverages machine learning algorithms (XGBoost and Random Forest) to predict retail sales based on historical data. The system provides accurate demand forecasts to support inventory management, resource planning, and business strategy optimization.

**Key Capabilities:**
- Multi-model ensemble approach (XGBoost + Random Forest)
- Automated feature engineering with temporal and lag features
- Time-series aware train/test splitting
- Comprehensive model evaluation and comparison
- Feature importance analysis
- SQLite data persistence
- Production-ready error handling and logging

---

## Architecture

### System Components

```
Demand_Forecasting_Project/
│
├── retail_sales.csv              # Input dataset (3 months of sales data)
│
├── demand_forecasting.py         # Main forecasting engine
├── requirements.txt              # Python dependencies
├── README.md                     # Documentation (this file)
├── forecasting.log               # Execution logs (generated)
│
├── outputs/                      # Results and reports
│   ├── forecast_results.csv      # Actual vs Predicted sales
│   ├── feature_importance.csv    # Model feature importance rankings
│   └── model_metrics.csv         # Performance metrics for both models
│
├── models/                       # Trained models
│   └── xgb_model.pkl            # Serialized XGBoost model
│
└── database/                     # Data persistence
    └── retail.db                # SQLite database with cleaned data
```

### Processing Pipeline

```
1. Data Loading & Validation
   ↓
2. Data Cleaning & Quality Checks
   ↓
3. Exploratory Data Analysis (EDA)
   ↓
4. Feature Engineering (Lag + Rolling + Temporal)
   ↓
5. Time-Series Train/Test Split (80/20)
   ↓
6. Model Training (Random Forest + XGBoost)
   ↓
7. Model Evaluation & Selection
   ↓
8. Forecast Generation
   ↓
9. Results Export
   ↓
10. SQLite Persistence
```

---

## Dataset Description

### Source Data: retail_sales.csv

**Dimensions:** 288 records × 8 columns (3 months of historical data)

**Columns:**

| Column | Type | Description |
|--------|------|-------------|
| `date` | DateTime | Transaction date (YYYY-MM-DD format) |
| `store_id` | String | Store identifier (S001, S002, S003) |
| `item_id` | String | Product identifier (I001, I002, I003) |
| `sales` | Float | Sales amount in currency units |
| `price` | Float | Product price |
| `promo` | Integer | Promotional flag (0 = no promo, 1 = promotion active) |
| `weekday` | Integer | Day of week (1-7) |
| `month` | Integer | Month number (1-12) |

**Data Characteristics:**
- 3 store locations
- 3 product items per store
- Daily transaction records
- Price variation: $15.50 - $48.00
- Sales range: $75 - $350 per transaction
- Promotional campaigns present

---

## Technologies & Libraries

### Core ML/Data Processing
- **Pandas 2.1.3** - Data manipulation and analysis
- **NumPy 1.24.3** - Numerical computing
- **scikit-learn 1.3.2** - Machine learning algorithms
- **XGBoost 2.0.2** - Gradient boosting for regression

### Database
- **SQLAlchemy 2.0.23** - ORM for database operations
- **SQLite3** - Lightweight embedded database

### Utilities
- **Python 3.8+** - Core language
- **Logging** - Built-in Python logging module
- **Pickle** - Model serialization

---

## How to Run

### Prerequisites

**System Requirements:**
- Python 3.8 or higher
- 4GB RAM minimum
- 500MB disk space

### Installation Steps

1. **Clone/Download the project**
   ```bash
   cd Demand_Forecasting_Project
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # macOS/Linux
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify installation**
   ```bash
   python -c "import pandas, xgboost, sklearn; print('✓ All packages installed')"
   ```

### Execute the Forecasting Engine

```bash
python demand_forecasting.py
```

**Expected Output:**
- Console logs showing progress at each stage
- Log file: `forecasting.log`
- Generated files in `outputs/` and `database/` directories

### Execution Time
- First run: ~15-30 seconds (model training included)
- Logs directory: Check `forecasting.log` for detailed execution logs

---

## Model Details

### Random Forest Regressor
**Hyperparameters:**
- Estimators: 200 decision trees
- Max Depth: 15 levels
- Random State: 42 (reproducibility)
- Parallelization: All CPU cores (-1)

**Characteristics:**
- Handles non-linear relationships well
- Feature importance via mean decrease impurity
- Robust to outliers

### XGBoost Regressor
**Hyperparameters:**
- Estimators: 300 boosting rounds
- Learning Rate: 0.05 (slow but steady)
- Max Depth: 8 levels
- Subsample: 0.8 (80% of training data)
- Column Sample: 0.8 (80% of features)
- Random State: 42 (reproducibility)

**Characteristics:**
- Sequential tree building with gradient optimization
- Superior performance on tabular data
- Built-in regularization prevents overfitting

---

## Feature Engineering

### Engineered Features

| Feature | Type | Description |
|---------|------|-------------|
| `lag_1` | Lag | Previous day's sales |
| `lag_7` | Lag | Sales from 7 days ago (weekly pattern) |
| `rolling_7` | Rolling | 7-day moving average |
| `rolling_30` | Rolling | 30-day moving average |
| `year` | Temporal | Year of transaction |
| `month` | Temporal | Month of transaction |
| `day` | Temporal | Day of month |
| `week` | Temporal | Week number (ISO) |
| `is_weekend` | Flag | Weekend indicator |

### Train/Test Split
- **Strategy:** Time-series aware split (no data leakage)
- **Ratio:** 80% training / 20% testing
- **Records:** ~230 training, ~58 testing

---

## Output Files

### 1. forecast_results.csv
Contains prediction results for each test sample:

```
Actual_Sales,Predicted_Sales,Difference,Abs_Error,Percentage_Error
150,148.5,-1.5,1.5,1.00
200,202.3,2.3,2.3,1.15
75,73.8,-1.2,1.2,1.60
...
```

**Columns:**
- `Actual_Sales`: Observed sales value
- `Predicted_Sales`: Model prediction
- `Difference`: Prediction error (Actual - Predicted)
- `Abs_Error`: Absolute prediction error
- `Percentage_Error`: Error as percentage of actual

### 2. feature_importance.csv
Ranked feature importance from the best model:

```
Feature,Importance
rolling_30,0.2850
rolling_7,0.2125
lag_7,0.1850
lag_1,0.1200
month,0.1050
price,0.0450
...
```

### 3. model_metrics.csv
Performance comparison of both models:

```
Model,R2_Score,MAE,RMSE
RANDOM FOREST,0.9450,12.50,16.75
XGBOOST,0.9620,10.30,14.20
```

**Metrics:**
- **R² Score:** Coefficient of determination (0-1, higher is better)
- **MAE:** Mean Absolute Error (average absolute deviation)
- **RMSE:** Root Mean Squared Error (penalizes large errors)

---

## Logging & Monitoring

### Log Output
The system generates comprehensive logs in two places:

1. **Console Output** - Real-time progress
2. **forecasting.log** - Persistent log file

### Log Levels
- **INFO:** Major milestones and statistics
- **ERROR:** Issues and exceptions

### Example Log Messages
```
2024-01-15 14:30:45,123 - INFO - Loading data from /path/to/retail_sales.csv
2024-01-15 14:30:46,234 - INFO - ✓ Data loaded successfully. Shape: (288, 8)
2024-01-15 14:30:46,345 - INFO - Starting feature engineering...
2024-01-15 14:30:47,456 - INFO - ✓ Feature engineering completed. New shape: (281, 17)
2024-01-15 14:31:15,567 - INFO - ✓ Model training completed
```

---

## Error Handling

### Exception Coverage

The system handles:

1. **FileNotFoundError** - Missing input data file
2. **ValueError** - Missing required columns, empty dataset
3. **IOError** - File write operations
4. **DatabaseError** - SQLite operations
5. **ModelError** - Training/prediction issues

All exceptions are:
- Logged with full context
- Descriptive error messages provided
- Graceful termination with exit code

---

## Power BI Dashboard Integration

### Connecting to SQLite Database

1. **Open Power BI Desktop**

2. **Get Data:**
   - Home → Get Data → More...
   - Search "SQLite"
   - Select "SQLite database"
   - Click Connect

3. **Browse Database:**
   - Navigate to `database/retail.db`
   - Select `retail_sales` table
   - Click Load

4. **Create Visualizations:**

   **Recommended Dashboards:**
   
   a) **Sales Performance**
   - Line chart: Sales trend over time
   - Card: Total sales, Average sales
   - Slicer: Store ID, Item ID
   
   b) **Store Analysis**
   - Column chart: Sales by store
   - Map: Geographic distribution (if coordinates available)
   - Gauge: Store performance vs target
   
   c) **Product Analysis**
   - Bar chart: Top products by sales
   - Pie chart: Sales distribution by product
   - Matrix: Sales by store and product
   
   d) **Promotional Impact**
   - Comparison: Sales with/without promos
   - Line chart: Sales trend with promo overlay
   - KPI: Promo ROI calculation

5. **Import Forecast Results:**
   - Get Data → CSV
   - Load `outputs/forecast_results.csv`
   - Create scatter plot: Actual vs Predicted sales

### Sample DAX Queries

```dax
# Total Sales
Total_Sales = SUM(retail_sales[sales])

# Average Sales
Avg_Sales = AVERAGE(retail_sales[sales])

# Promo Impact
Promo_Sales = CALCULATE(SUM(retail_sales[sales]), retail_sales[promo]=1)

# Month-over-Month Growth
MoM_Growth = DIVIDE(
    [Total_Sales] - 
    CALCULATE([Total_Sales], DATEADD(retail_sales[date],-1,MONTH)),
    CALCULATE([Total_Sales], DATEADD(retail_sales[date],-1,MONTH))
)
```

---

## Model Performance Interpretation

### R² Score (Coefficient of Determination)
- **Definition:** Proportion of variance explained by the model
- **Range:** 0 to 1 (higher is better)
- **Interpretation:**
  - 0.95+: Excellent fit
  - 0.90-0.95: Very good fit
  - 0.80-0.90: Good fit
  - <0.80: Needs improvement

### MAE (Mean Absolute Error)
- **Definition:** Average absolute difference between actual and predicted
- **Unit:** Same as target variable ($)
- **Interpretation:**
  - Lower is better
  - Represents typical prediction error in dollars

### RMSE (Root Mean Squared Error)
- **Definition:** Square root of average squared differences
- **Penalizes:** Large errors more heavily than MAE
- **Interpretation:**
  - Lower is better
  - RMSE ≥ MAE always (equal when no outliers)

---

## Troubleshooting

### Issue: Missing data file
**Solution:**
```bash
# Verify retail_sales.csv exists in project root
ls -la retail_sales.csv  # Linux/macOS
dir retail_sales.csv     # Windows
```

### Issue: Module not found errors
**Solution:**
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Issue: Permission denied (database)
**Solution:**
```bash
# Remove old database and re-run
rm database/retail.db
python demand_forecasting.py
```

### Issue: Low model performance (R² < 0.80)
**Causes & Solutions:**
1. Limited data - Collect more historical records
2. Feature relevance - Add domain-specific features
3. Hyperparameter tuning - Adjust model parameters
4. Data quality - Check for outliers and errors

---

## Extending the Project

### Adding New Features
```python
# In create_features() function
df['seasonal_index'] = df['date'].dt.month % 4
df['price_change'] = df['price'].pct_change()
```

### Using Different Models
```python
# In train_models() function
from sklearn.neural_network import MLPRegressor
mlp_model = MLPRegressor(...)
models['mlp'] = mlp_model
```

### Hyperparameter Tuning
```python
from sklearn.model_selection import GridSearchCV
param_grid = {'n_estimators': [100, 200, 300], 'max_depth': [10, 15, 20]}
grid_search = GridSearchCV(RandomForestRegressor(), param_grid)
```

### Cross-Validation
```python
from sklearn.model_selection import cross_val_score
scores = cross_val_score(model, X, y, cv=5, scoring='r2')
```

---

## Performance Benchmarks

**Typical Execution Metrics:**

| Metric | Value |
|--------|-------|
| Data Loading | < 0.5 seconds |
| Feature Engineering | 1-2 seconds |
| RF Training | 5-10 seconds |
| XGB Training | 3-5 seconds |
| Model Evaluation | < 1 second |
| Total Execution | 15-30 seconds |
| Memory Usage | 200-400 MB |

---

## Best Practices

1. **Data Quality:** Regular data validation and cleaning
2. **Feature Engineering:** Domain expertise + statistical analysis
3. **Train/Test Split:** Always time-series aware for temporal data
4. **Model Monitoring:** Track performance metrics over time
5. **Version Control:** Use Git for code management
6. **Documentation:** Maintain up-to-date README and code comments
7. **Validation:** Test with new data regularly
8. **Logging:** Enable detailed logging for production use

---

## Future Enhancements

1. **Deep Learning:** LSTM/GRU for sequence learning
2. **Ensemble Methods:** Voting/stacking of multiple models
3. **Automated ML:** AutoML for hyperparameter tuning
4. **Real-time Updates:** Continuous model retraining
5. **API Development:** RESTful API for predictions
6. **Anomaly Detection:** Outlier identification
7. **Confidence Intervals:** Prediction uncertainty quantification
8. **Explainability:** SHAP values for model interpretability

---

## License & Attribution

This project is provided as-is for educational and commercial use.

---

## Support & Contact

For questions or issues:
1. Check the troubleshooting section
2. Review `forecasting.log` for error details
3. Verify all dependencies are installed correctly

---

## Summary

The Customer Demand Forecasting Engine is a comprehensive, production-ready system for retail demand prediction. It combines machine learning best practices with practical implementation to deliver:

✓ Accurate sales forecasts
✓ Feature importance insights
✓ Model performance metrics
✓ Persistent data storage
✓ Comprehensive logging
✓ Enterprise-grade error handling
✓ Easy Power BI integration

**Ready to deploy and scale to larger datasets!**

---

*Last Updated: 2024-01-15*
*Version: 1.0.0*
