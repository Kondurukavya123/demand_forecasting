# Power BI Dashboard Setup Guide
## Customer Demand Forecasting Engine

---

## QUICK START - 3 STEPS

### Step 1: Connect to SQLite Database
```
In Power BI Desktop:
1. Get Data → SQLite database
2. Navigate to: \tmp\Demand_Forecasting_Project\database\retail.db
3. Select table: retail_sales
4. Load
```

### Step 2: Import CSV Results
```
1. Get Data → Text/CSV
2. Import each file:
   - \tmp\Demand_Forecasting_Project\outputs\forecast_results.csv
   - \tmp\Demand_Forecasting_Project\outputs\feature_importance.csv
   - \tmp\Demand_Forecasting_Project\outputs\model_metrics.csv
3. Load all
```

### Step 3: Create Relationships
```
In Power BI Model View:
- No relationships needed for independent analysis
- Each table can be analyzed separately
```

---

## DASHBOARD 1: SALES PERFORMANCE

### Page Setup
**Title:** Sales Performance Dashboard

### Visualizations

#### 1. Total Sales Card
```
Field: SUM(retail_sales[sales])
Format: Currency ($)
Measure Name: Total Sales
```

#### 2. Average Sales Card
```
Field: AVERAGE(retail_sales[sales])
Format: Currency ($)
Measure Name: Average Sales
```

#### 3. Record Count Card
```
Field: COUNT(retail_sales[sales])
Format: Number
Measure Name: Total Transactions
```

#### 4. Sales Trend Line Chart
```
Axis: retail_sales[date] (Date Hierarchy - Month)
Values: SUM(retail_sales[sales])
Title: Monthly Sales Trend
```

#### 5. Sales by Store Column Chart
```
Axis: retail_sales[store_id]
Values: SUM(retail_sales[sales])
Sort: Descending
Title: Sales by Store
Colors: Azure
```

#### 6. Sales by Product Column Chart
```
Axis: retail_sales[item_id]
Values: SUM(retail_sales[sales])
Sort: Descending
Title: Sales by Product
Colors: Green
```

#### 7. Sales by Day of Week Clustered Column
```
Axis: retail_sales[weekday]
Values: SUM(retail_sales[sales])
Title: Sales by Day of Week
Labels: Monday(1), Tuesday(2), ..., Sunday(7)
```

#### 8. Sales by Month Pie Chart
```
Legend: retail_sales[month]
Values: SUM(retail_sales[sales])
Title: Sales Distribution by Month
```

---

## DASHBOARD 2: FORECAST ANALYSIS

### Page Setup
**Title:** Forecast Accuracy & Model Performance

### Visualizations

#### 1. Forecast vs Actual Scatter Plot
```
X-Axis: forecast_results[Actual_Sales]
Y-Axis: forecast_results[Predicted_Sales]
Title: Forecast Accuracy
Note: Points on diagonal = perfect prediction
```

#### 2. Mean Absolute Error Card
```
DAX Measure:
MAE = AVERAGE(forecast_results[Abs_Error])
Format: Currency ($)
```

#### 3. Root Mean Squared Error Card
```
DAX Measure:
RMSE = SQRT(SUMX(forecast_results, forecast_results[Difference]^2) / COUNT(forecast_results[Difference]))
Format: Currency ($)
```

#### 4. R² Score Card
```
Import from: model_metrics[R2_Score]
Filter: Model = "RF" (Best Model)
Format: Percentage (0.40)
```

#### 5. Prediction Error Distribution Histogram
```
Bins: forecast_results[Percentage_Error]
Values: COUNT(forecast_results[Percentage_Error])
Title: Error Distribution (%)
```

#### 6. Actual vs Predicted Line Chart
```
Axis: Index/Row Number (1-48)
Line 1: forecast_results[Actual_Sales] (Blue)
Line 2: forecast_results[Predicted_Sales] (Red)
Title: Forecast Line Plot
```

#### 7. Model Comparison Table
```
Rows: model_metrics[Model]
Columns: 
  - model_metrics[R2_Score]
  - model_metrics[MAE]
  - model_metrics[RMSE]
Title: Model Performance Comparison
```

#### 8. Percentage Error Distribution Box Plot
```
Category: Dummy (All)
Values: forecast_results[Percentage_Error]
Title: Forecast Error Range
```

---

## DASHBOARD 3: FEATURE IMPORTANCE

### Page Setup
**Title:** Feature Engineering & Importance Analysis

### Visualizations

#### 1. Feature Importance Bar Chart
```
Axis: feature_importance[Feature]
Values: feature_importance[Importance]
Sort: Descending
Colors: Gradient (Purple to Blue)
Title: Feature Importance Ranking
```

#### 2. Cumulative Importance Line
```
DAX Measure:
Feature_Cumulative = SUMX(
    FILTER(
        feature_importance,
        feature_importance[Importance] >= MAX(feature_importance[Importance])
    ),
    feature_importance[Importance]
)
```

#### 3. Top 3 Features Cards
```
Card 1: TOPN(1, feature_importance, [Importance], DESC)
Card 2: TOPN(2, feature_importance, [Importance], DESC)
Card 3: TOPN(3, feature_importance, [Importance], DESC)
```

#### 4. Feature Importance Pie Chart
```
Legend: feature_importance[Feature]
Values: feature_importance[Importance]
Title: Feature Contribution to Model
```

#### 5. Pareto Chart (80/20)
```
X-Axis: feature_importance[Feature] (Sorted)
Column: feature_importance[Importance]
Line: Cumulative %
Title: Pareto Chart - 80/20 Analysis
```

---

## DASHBOARD 4: PROMOTIONAL IMPACT

### Page Setup
**Title:** Promotional Analysis & Pricing

### Visualizations

#### 1. Sales with vs without Promotion
```
DAX Measures:
Sales_With_Promo = CALCULATE(SUM(retail_sales[sales]), retail_sales[promo]=1)
Sales_Without_Promo = CALCULATE(SUM(retail_sales[sales]), retail_sales[promo]=0)

Visualization: Clustered Column
Title: Sales by Promotion Status
```

#### 2. Promo Effectiveness Card
```
DAX Measure:
Promo_Lift = 
    DIVIDE(
        [Sales_With_Promo] - [Sales_Without_Promo],
        [Sales_Without_Promo]
    ) * 100
Format: Percentage
Title: Promotion Lift (%)
```

#### 3. Average Price Distribution Histogram
```
Bins: retail_sales[price]
Values: COUNT(retail_sales[price])
Title: Price Distribution
```

#### 4. Sales vs Price Scatter Plot
```
X-Axis: retail_sales[price]
Y-Axis: retail_sales[sales]
Color: retail_sales[promo] (Blue=No, Red=Yes)
Title: Price vs Sales Relationship
```

#### 5. Average Sales by Price Range Table
```
Buckets: 
  <$20: Low
  $20-$30: Medium
  >$30: High

Values: AVERAGE(retail_sales[sales])
Title: Average Sales by Price Segment
```

#### 6. Transaction Count by Promo
```
Pie Chart:
Slices: retail_sales[promo]
Values: COUNT(retail_sales[sales])
Title: Transaction Distribution
```

---

## DASHBOARD 5: TIME SERIES ANALYSIS

### Page Setup
**Title:** Temporal Patterns & Trends

### Visualizations

#### 1. Daily Sales Trend Line
```
X-Axis: retail_sales[date] (Date - No Hierarchy)
Y-Axis: SUM(retail_sales[sales])
Title: Daily Sales Trend
Trend Line: Linear
```

#### 2. Sales by Hour/Day Matrix
```
Rows: retail_sales[date]
Columns: retail_sales[store_id]
Values: SUM(retail_sales[sales])
Format: Heatmap
Title: Sales Heatmap (Date × Store)
```

#### 3. Weekly Pattern Line Chart
```
X-Axis: retail_sales[weekday] (1-7)
Y-Axis: AVERAGE(retail_sales[sales])
Title: Average Sales by Day of Week
Labels: 
  1=Monday, 2=Tuesday, 3=Wednesday, 4=Thursday,
  5=Friday, 6=Saturday, 7=Sunday
```

#### 4. Monthly Sales Comparison Bar
```
X-Axis: retail_sales[month]
Y-Axis: SUM(retail_sales[sales])
Title: Monthly Sales Comparison
Colors: Sequential
```

#### 5. Store Trend Comparison Line
```
X-Axis: retail_sales[date]
Y-Axis: SUM(retail_sales[sales])
Legend: retail_sales[store_id]
Title: Store Performance Over Time
Lines: 3 (One per store)
```

#### 6. Sales Volatility Card
```
DAX Measure:
Sales_StdDev = STDEVX.P(retail_sales, retail_sales[sales])
Format: Currency ($)
Title: Sales Volatility (Std Dev)
```

---

## DASHBOARD 6: STORE ANALYTICS

### Page Setup
**Title:** Store Performance Deep Dive

### Filters
```
Slicer: retail_sales[store_id]
Type: Dropdown
Title: Select Store
```

### Visualizations

#### 1. Store Total Sales Card
```
DAX Measure:
Store_Total = CALCULATE(SUM(retail_sales[sales]))
Format: Currency ($)
```

#### 2. Store Average Transaction Card
```
DAX Measure:
Store_Avg_Transaction = CALCULATE(AVERAGE(retail_sales[sales]))
Format: Currency ($)
```

#### 3. Store Product Performance Table
```
Rows: retail_sales[item_id]
Columns: SUM(retail_sales[sales])
Sort: Descending
Title: Products by Store
```

#### 4. Store Promo Performance
```
X-Axis: retail_sales[promo]
Y-Axis: SUM(retail_sales[sales])
Title: Promotion Performance in Store
```

#### 5. Store Sales Trend
```
X-Axis: retail_sales[date]
Y-Axis: SUM(retail_sales[sales])
Title: Sales Trend for Selected Store
```

---

## DAX FORMULAS LIBRARY

### Sales Metrics
```dax
Total_Sales = SUM(retail_sales[sales])

Average_Sales = AVERAGE(retail_sales[sales])

Min_Sales = MIN(retail_sales[sales])

Max_Sales = MAX(retail_sales[sales])

Sales_Variance = VAR.P(retail_sales[sales])

Sales_StdDev = STDEVX.P(retail_sales, retail_sales[sales])

Sales_CoV = DIVIDE([Sales_StdDev], [Average_Sales])
```

### Promotional Analysis
```dax
Sales_With_Promo = CALCULATE(SUM(retail_sales[sales]), retail_sales[promo]=1)

Sales_Without_Promo = CALCULATE(SUM(retail_sales[sales]), retail_sales[promo]=0)

Promo_Count = CALCULATE(COUNT(retail_sales[sales]), retail_sales[promo]=1)

Promo_Percentage = DIVIDE([Promo_Count], COUNT(retail_sales[sales])) * 100

Promo_Lift = DIVIDE([Sales_With_Promo] - [Sales_Without_Promo], [Sales_Without_Promo]) * 100

Avg_Sales_Promo = DIVIDE([Sales_With_Promo], [Promo_Count])

Avg_Sales_No_Promo = DIVIDE([Sales_Without_Promo], COUNT(retail_sales[sales]) - [Promo_Count])
```

### Forecast Metrics
```dax
MAE = AVERAGE(forecast_results[Abs_Error])

MAPE = AVERAGE(forecast_results[Percentage_Error])

MSE = SUMX(forecast_results, forecast_results[Difference]^2) / COUNT(forecast_results[Difference])

RMSE = SQRT([MSE])

R2 = 1 - DIVIDE(SUMX(forecast_results, forecast_results[Difference]^2), 
                  SUMX(forecast_results, (forecast_results[Actual_Sales] - [Average_Actual])^2))

Average_Actual = AVERAGE(forecast_results[Actual_Sales])

Average_Predicted = AVERAGE(forecast_results[Predicted_Sales])

Forecast_Bias = [Average_Predicted] - [Average_Actual]
```

### Store & Product Analysis
```dax
Total_Stores = DISTINCTCOUNT(retail_sales[store_id])

Total_Products = DISTINCTCOUNT(retail_sales[item_id])

Total_Transactions = COUNT(retail_sales[sales])

Avg_Transaction_Size = DIVIDE([Total_Sales], [Total_Transactions])

Transactions_Per_Store = DIVIDE([Total_Transactions], [Total_Stores])

Sales_Per_Product = DIVIDE([Total_Sales], [Total_Products])
```

### Time-based Analysis
```dax
Sales_YTD = CALCULATE([Total_Sales], DATESYTD(retail_sales[date]))

Sales_MTD = CALCULATE([Total_Sales], DATESMTD(retail_sales[date]))

Sales_Previous_Month = CALCULATE([Total_Sales], 
    DATEADD(retail_sales[date], -1, MONTH))

MoM_Growth = DIVIDE([Total_Sales] - [Sales_Previous_Month], [Sales_Previous_Month]) * 100

Avg_Daily_Sales = DIVIDE([Total_Sales], DISTINCTCOUNT(retail_sales[date]))

Peak_Sales_Date = MAXX(VALUES(retail_sales[date]), [Total_Sales])
```

### Feature Importance
```dax
Top_Feature = MAXX(TOPN(1, feature_importance, [Importance]), feature_importance[Feature])

Top_Feature_Importance = MAXX(TOPN(1, feature_importance, [Importance]), feature_importance[Importance])

Top_3_Importance = SUMX(TOPN(3, feature_importance, [Importance]), feature_importance[Importance])

Feature_Concentration = DIVIDE([Top_3_Importance], SUM(feature_importance[Importance])) * 100
```

---

## DASHBOARD LAYOUT RECOMMENDATION

### Page 1: Executive Summary
- 4 KPI Cards (Total Sales, Avg Sales, Transactions, Growth %)
- 2 Trend Charts (Sales Over Time, Store Comparison)
- 1 Model Metrics Table

### Page 2: Forecasting Deep Dive
- Forecast vs Actual Scatter
- Error Distribution
- Model Comparison
- Accuracy Metrics

### Page 3: Feature Analysis
- Feature Importance Bar
- Pareto Chart
- Feature Statistics Table

### Page 4: Operational Analytics
- Store Performance Slicer
- Store Sales Breakdown
- Product Analysis by Store
- Promotional Impact

### Page 5: Temporal Patterns
- Daily/Weekly/Monthly Trends
- Heatmap (Date × Store)
- Volatility Metrics

---

## COLOR SCHEME RECOMMENDATION

```
Primary Colors:
- Sales: Azure Blue (#0078D4)
- Forecast: Forest Green (#107C10)
- Error: Coral Red (#E81123)
- Promotional: Gold (#FFB900)

Text:
- Dark: #323130
- Light: #FFFFFF

Background:
- Light: #F3F2F1
- Dark: #333333
```

---

## INTERACTIVITY SETUP

### Slicers to Add
1. Date Range Slicer
2. Store ID Dropdown
3. Product ID Dropdown
4. Promo Status Toggle (Yes/No)

### Drill-through Actions
```
From Store Chart → To Store Detail Page
From Product Chart → To Product Detail Page
From Date Trend → To Daily Detail Page
```

### Bookmarks
```
Bookmark 1: Executive View (All stores, summary metrics)
Bookmark 2: Store Deep Dive (Selected store, detailed analysis)
Bookmark 3: Forecast View (Prediction analysis)
```

---

## POWER QUERY M FORMULAS

### Transform retail_sales Table
```powerquery
let
    Source = Sql.Database("localhost", "retail.db"),
    Navigation = Source{[Schema="main",Item="retail_sales"]}[Data],
    #"Changed Type" = Table.TransformColumnTypes(Navigation,{
        {"date", type date},
        {"store_id", type text},
        {"item_id", type text},
        {"sales", type number},
        {"price", type number},
        {"promo", type logical},
        {"weekday", type number},
        {"month", type number}
    }),
    #"Added DayName" = Table.AddColumn(#"Changed Type", "DayName", 
        each Text.From({[weekday]})
    )
in
    #"Added DayName"
```

---

## PERFORMANCE OPTIMIZATION

### Create Aggregation Tables
```dax
// Sales by Store Summary
Sales_Store_Summary = 
    SUMMARIZE(
        retail_sales,
        retail_sales[store_id],
        "Total_Sales", SUM(retail_sales[sales]),
        "Avg_Sales", AVERAGE(retail_sales[sales]),
        "Count", COUNT(retail_sales[sales])
    )

// Sales by Date Summary
Sales_Date_Summary = 
    SUMMARIZE(
        retail_sales,
        retail_sales[date],
        "Daily_Sales", SUM(retail_sales[sales]),
        "Transaction_Count", COUNT(retail_sales[sales])
    )
```

---

## EXPORT OPTIONS

From Power BI Desktop:
```
File → Export
Options:
  - PDF (Static Report)
  - PowerPoint (Presentation)
  - Excel (Data Export)
  - Web (Publish to Power BI Service)
```

---

## MOBILE OPTIMIZATION

For viewing on mobile (phones/tablets):
```
In Power BI Service:
1. Edit Report → Mobile Layout
2. Rearrange visuals for portrait view
3. Remove non-essential charts
4. Enlarge text for readability
5. Simplify filters
```

---

## DEPLOYMENT TO POWER BI SERVICE

```
1. Save in Power BI Desktop
2. File → Publish
3. Select Workspace
4. Connect to Scheduled Refresh (if data updates)
5. Share with team members
```

---

**Dashboard Created: 2026-06-05**
**Version: 1.0.0**
**Status: Ready for Implementation**
