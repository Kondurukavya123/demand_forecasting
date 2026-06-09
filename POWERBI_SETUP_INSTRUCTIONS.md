# Power BI Dashboard - STEP-BY-STEP SETUP

## Quick Summary of 6 Dashboards Included

| Dashboard | Purpose | Key Metrics |
|-----------|---------|------------|
| **1. Sales Performance** | Overall business metrics | Total Sales, Avg Sales, Trends |
| **2. Forecast Analysis** | Model accuracy evaluation | MAE, RMSE, R² Score |
| **3. Feature Importance** | ML insights | Top Features, Pareto Chart |
| **4. Promotional Impact** | Promo effectiveness | Lift %, Sales Comparison |
| **5. Time Series Analysis** | Temporal patterns | Daily/Weekly/Monthly Trends |
| **6. Store Analytics** | Store performance | Store Comparison, Deep Dive |

---

## STEP-BY-STEP SETUP GUIDE

### PART 1: PREPARE YOUR DATA

#### Step 1.1: Verify all files exist
```
Location: \tmp\Demand_Forecasting_Project\

Required Files:
  ✓ database\retail.db
  ✓ outputs\forecast_results.csv
  ✓ outputs\feature_importance.csv
  ✓ outputs\model_metrics.csv
```

#### Step 1.2: Open Power BI Desktop
```
Start → Power BI Desktop
or
Download from: https://powerbi.microsoft.com/desktop
```

---

### PART 2: IMPORT DATA

#### Step 2.1: Import SQLite Database
```
1. Click "Get Data" → More...
2. Search "SQLite"
3. Click "SQLite database"
4. Click "Connect"
5. Navigate to: \tmp\Demand_Forecasting_Project\database\retail.db
6. Click "Open"
7. In Navigator, select "retail_sales" table
8. Click "Load"

✓ You now have: retail_sales table (236 records, 8 columns)
```

#### Step 2.2: Import Forecast Results
```
1. Click "Get Data" → Text/CSV
2. Navigate to: \tmp\Demand_Forecasting_Project\outputs\forecast_results.csv
3. Click "Load"
4. In "Transform Data" window, click "Load" (default settings OK)

✓ You now have: forecast_results table (48 records, 5 columns)
```

#### Step 2.3: Import Feature Importance
```
1. Click "Get Data" → Text/CSV
2. Navigate to: \tmp\Demand_Forecasting_Project\outputs\feature_importance.csv
3. Click "Load"

✓ You now have: feature_importance table (8 records, 2 columns)
```

#### Step 2.4: Import Model Metrics
```
1. Click "Get Data" → Text/CSV
2. Navigate to: \tmp\Demand_Forecasting_Project\outputs\model_metrics.csv
3. Click "Load"

✓ You now have: model_metrics table (2 records, 4 columns)
```

---

### PART 3: DATA MODELING

#### Step 3.1: Set Column Data Types
```
In Power Query Editor (Transform Data):

retail_sales:
  - date → Date
  - store_id → Text
  - item_id → Text
  - sales → Decimal Number
  - price → Decimal Number
  - promo → Whole Number
  - weekday → Whole Number
  - month → Whole Number

forecast_results:
  - Actual_Sales → Decimal Number
  - Predicted_Sales → Decimal Number
  - Difference → Decimal Number
  - Abs_Error → Decimal Number
  - Percentage_Error → Decimal Number

feature_importance:
  - Feature → Text
  - Importance → Decimal Number

model_metrics:
  - Model → Text
  - R2_Score → Decimal Number
  - MAE → Decimal Number
  - RMSE → Decimal Number
```

#### Step 3.2: Close & Apply
```
Click "Close & Apply" to finish data import
```

---

### PART 4: CREATE DASHBOARD 1 - SALES PERFORMANCE

#### Step 4.1: Create New Page
```
In Report View:
Click "+" at bottom
Rename page to "Sales Performance"
```

#### Step 4.2: Add KPI Card 1 - Total Sales
```
1. In Visualizations panel, select "Card"
2. Drag "sales" field from retail_sales table to "Fields"
3. In field dropdown, select "Sum"
4. Click "Format" 
5. Under Display units, select "$K" (Thousands)
6. Title: "Total Sales"
```

#### Step 4.3: Add KPI Card 2 - Average Sales
```
1. Insert new Card
2. Drag "sales" field to visualization
3. Select "Average" in dropdown
4. Title: "Average Sales Per Transaction"
```

#### Step 4.4: Add KPI Card 3 - Transaction Count
```
1. Insert new Card
2. Drag "sales" field to visualization
3. Select "Count" in dropdown
4. Title: "Total Transactions"
```

#### Step 4.5: Add Sales Trend Line Chart
```
1. Select "Line Chart" visualization
2. Axis: Drag "date" field (Date hierarchy - Month)
3. Values: Drag "sales" field (Sum)
4. Title: "Monthly Sales Trend"
5. Enable Trend line (Format → Analytics)
```

#### Step 4.6: Add Sales by Store
```
1. Select "Column Chart"
2. Axis: Drag "store_id" field
3. Values: Drag "sales" field (Sum)
4. Sort by Values (Descending)
5. Title: "Sales by Store"
```

#### Step 4.7: Add Sales by Product
```
1. Select "Column Chart"
2. Axis: Drag "item_id" field
3. Values: Drag "sales" field (Sum)
4. Sort by Values (Descending)
5. Title: "Sales by Product"
```

#### Step 4.8: Add Day of Week Analysis
```
1. Select "Column Chart"
2. Axis: Drag "weekday" field
3. Values: Drag "sales" field (Average)
4. Title: "Average Sales by Day of Week"
5. X-axis labels: 
   Mon, Tue, Wed, Thu, Fri, Sat, Sun (1-7)
```

---

### PART 5: CREATE DASHBOARD 2 - FORECAST ANALYSIS

#### Step 5.1: Create New Page
```
Click "+" at bottom
Rename to "Forecast Analysis"
```

#### Step 5.2: Add Forecast vs Actual Scatter
```
1. Select "Scatter Chart"
2. X-Axis: Drag "Actual_Sales" from forecast_results
3. Y-Axis: Drag "Predicted_Sales"
4. Title: "Forecast Accuracy Scatter"
5. Add Trend line (Should be diagonal)
```

#### Step 5.3: Add Forecast Error Card
```
1. Insert Card visualization
2. Create DAX Measure: 
   MAE = AVERAGE(forecast_results[Abs_Error])
3. Drag new measure to card
4. Title: "Mean Absolute Error ($)"
```

#### Step 5.4: Add Accuracy Metric Card
```
1. Insert Card
2. Drag "R2_Score" from model_metrics
3. Format as percentage
4. Title: "R² Score"
```

#### Step 5.5: Add Prediction Error Distribution
```
1. Select "Histogram" visualization
2. Drag "Percentage_Error" from forecast_results
3. Title: "Prediction Error Distribution (%)"
4. Adjust bin size to 2
```

#### Step 5.6: Add Actual vs Predicted Line
```
1. Select "Line Chart"
2. X-Axis: Create index column (1-48)
3. Y-Axis (Multiple):
   - Line 1: "Actual_Sales" (Blue)
   - Line 2: "Predicted_Sales" (Red)
4. Title: "Sales Forecast Line Plot"
5. Show data labels
```

#### Step 5.7: Add Model Comparison Table
```
1. Select "Table" visualization
2. Columns:
   - model_metrics[Model]
   - model_metrics[R2_Score]
   - model_metrics[MAE]
   - model_metrics[RMSE]
3. Format as percentage (R2_Score)
4. Title: "Model Performance Metrics"
```

---

### PART 6: CREATE DASHBOARD 3 - FEATURE IMPORTANCE

#### Step 6.1: Create New Page
```
Click "+" at bottom
Rename to "Feature Importance"
```

#### Step 6.2: Add Feature Importance Bar Chart
```
1. Select "Horizontal Bar Chart"
2. Axis: Drag "Feature" field
3. Values: Drag "Importance" field
4. Sort by Importance (Descending)
5. Color: Gradient (Light to Dark Blue)
6. Title: "Feature Importance Ranking"
7. Show data labels as percentage
```

#### Step 6.3: Add Top 3 Features Cards
```
1. Create 3 Card visualizations
2. Card 1: Top Feature Name
   DAX: TOPN(1, feature_importance, [Importance])
3. Card 2: 2nd Feature
   DAX: TOPN(2, feature_importance, [Importance])
4. Card 3: 3rd Feature
   DAX: TOPN(3, feature_importance, [Importance])
```

#### Step 6.4: Add Feature Pie Chart
```
1. Select "Pie Chart"
2. Legend: "Feature"
3. Values: "Importance" (Sum)
4. Title: "Feature Contribution %"
5. Show percentages in legend
```

#### Step 6.5: Add Feature Details Table
```
1. Select "Table"
2. Columns:
   - Feature (sorted A-Z)
   - Importance (formatted as %)
3. Title: "Complete Feature Ranking"
4. Add conditional formatting (color scale)
```

---

### PART 7: CREATE DASHBOARD 4 - PROMOTIONAL ANALYSIS

#### Step 7.1: Create New Page
```
Click "+" at bottom
Rename to "Promotional Impact"
```

#### Step 7.2: Add Promo vs No Promo Sales
```
1. Select "Column Chart"
2. Create two DAX measures:
   With_Promo = CALCULATE(SUM(retail_sales[sales]), retail_sales[promo]=1)
   Without_Promo = CALCULATE(SUM(retail_sales[sales]), retail_sales[promo]=0)
3. Add both to Values
4. Title: "Sales: With vs Without Promotion"
5. Colors: Red (With), Blue (Without)
```

#### Step 7.3: Add Promo Lift Metric Card
```
1. Insert Card
2. Create DAX Measure:
   Promo_Lift = DIVIDE([With_Promo] - [Without_Promo], [Without_Promo]) * 100
3. Format as percentage with 1 decimal
4. Title: "Promotion Lift (%)"
```

#### Step 7.4: Add Price vs Sales Scatter
```
1. Select "Scatter Chart"
2. X-Axis: Drag "price"
3. Y-Axis: Drag "sales"
4. Legend: Drag "promo" (Blue=No, Red=Yes)
5. Title: "Price vs Sales Relationship"
```

#### Step 7.5: Add Promo Distribution Pie
```
1. Select "Pie Chart"
2. Legend: "promo"
3. Values: Count of sales
4. Title: "Transaction Distribution (% with Promo)"
```

---

### PART 8: CREATE DASHBOARD 5 - TIME SERIES

#### Step 8.1: Create New Page
```
Click "+" at bottom
Rename to "Time Series Analysis"
```

#### Step 8.2: Add Daily Sales Trend
```
1. Select "Line Chart"
2. X-Axis: "date" (Date, not hierarchy)
3. Y-Axis: Sum of "sales"
4. Add Trend line
5. Title: "Daily Sales Trend"
6. Show reference line at average
```

#### Step 8.3: Add Weekly Pattern
```
1. Select "Column Chart"
2. X-Axis: "weekday"
3. Y-Axis: Average of "sales"
4. Title: "Average Sales by Day of Week"
5. X-axis labels: Mon-Sun
```

#### Step 8.4: Add Monthly Comparison
```
1. Select "Column Chart"
2. X-Axis: "month"
3. Y-Axis: Sum of "sales"
4. Title: "Monthly Sales Comparison"
5. Sort ascending by month
```

#### Step 8.5: Add Store Comparison Lines
```
1. Select "Line Chart"
2. X-Axis: "date" (Date, not hierarchy)
3. Y-Axis: Sum of "sales"
4. Legend: "store_id"
5. Title: "Store Performance Comparison"
6. Show 3 lines (one per store)
```

#### Step 8.6: Add Sales Volatility Card
```
1. Insert Card
2. Create DAX Measure:
   Volatility = STDEV(retail_sales[sales])
3. Title: "Sales Volatility (Std Dev)"
```

---

### PART 9: CREATE DASHBOARD 6 - STORE ANALYTICS

#### Step 9.1: Create New Page
```
Click "+" at bottom
Rename to "Store Analytics"
```

#### Step 9.2: Add Store Slicer
```
1. Select "Slicer" visualization
2. Drag "store_id" to visualization
3. Style: Dropdown
4. Title: "Select Store"
5. Apply to all visuals on page
```

#### Step 9.3: Add Store Total Sales Card
```
1. Insert Card
2. Drag "sales" field (Sum)
3. This will respond to store slicer
4. Title: "Store Total Sales"
```

#### Step 9.4: Add Product Performance Table
```
1. Select "Table"
2. Rows: "item_id"
3. Values: Sum of "sales"
4. Sort by Sales (Descending)
5. Title: "Product Sales in Selected Store"
```

#### Step 9.5: Add Promo Performance
```
1. Select "Column Chart"
2. X-Axis: "promo"
3. Y-Axis: Sum of "sales"
4. Title: "Promo Performance"
5. Responds to store slicer
```

---

### PART 10: ADD INTERACTIVITY

#### Step 10.1: Add Global Date Slicer
```
1. Go to "Sales Performance" page
2. Select "Slicer" visualization
3. Drag "date" field
4. Type: Between
5. Position at top
6. Use "Apply filter" button
```

#### Step 10.2: Configure Cross-filtering
```
Right-click on each chart:
Format → Interactions → Select interactions
Set how charts filter each other
```

#### Step 10.3: Create Bookmarks
```
View → Bookmarks
Add bookmark 1: "Executive Summary"
  (All data, summary view)
Add bookmark 2: "Deep Dive"
  (Detailed analysis)
```

---

### PART 11: FORMATTING & STYLING

#### Step 11.1: Set Theme
```
View → Themes → Select color scheme
Recommended: "Seattle" or custom blue theme
```

#### Step 11.2: Add Titles
```
Insert → Text Box
For each page, add title at top
Format: Bold, 24pt, Dark Blue
```

#### Step 11.3: Format Numbers
```
For each visualization:
Format → Axis → Values
- Sales/Currency: $ format, 0 decimals
- Percentages: % format, 2 decimals
- Averages: 2 decimal places
```

#### Step 11.4: Adjust Colors
```
Select visualization → Format → Colors
- Sales metrics: Blue shades
- Forecast: Green shades
- Errors: Red shades
- Promos: Gold shades
```

---

### PART 12: PUBLISH & SHARE

#### Step 12.1: Save Report
```
File → Save As
Location: \tmp\Demand_Forecasting_Project\
Filename: "Demand_Forecasting_Dashboard.pbix"
```

#### Step 12.2: Publish to Power BI Service (Optional)
```
1. Click "Publish" on Home ribbon
2. Select Workspace
3. Click "Select"
4. Report appears in Power BI Service
```

#### Step 12.3: Share with Team
```
In Power BI Service:
Share button → Add email addresses
Grant permissions (View/Edit)
```

---

## PERFORMANCE OPTIMIZATION TIPS

1. **Use Aggregated Tables** for large datasets
2. **Disable Auto-refresh** if not needed
3. **Use Query Folding** in Power Query
4. **Add Summary Slicers** to filter data early
5. **Combine Visuals** where possible
6. **Use Bookmarks** instead of multiple pages

---

## TROUBLESHOOTING

### Issue: Data not loading from SQLite
```
Solution:
1. Check file path exists
2. Ensure file is not locked
3. Close and reopen Power BI
4. Try importing as CSV instead
```

### Issue: Slow performance
```
Solution:
1. Check number of rows
2. Reduce date range in slicer
3. Use aggregation tables
4. Delete unused columns
5. Update Power BI to latest version
```

### Issue: Calculations not updating
```
Solution:
1. Click Refresh (Ctrl+R)
2. Clear cache: File → Options → Data Load
3. Check DAX formula for errors
4. Verify all fields are correct data type
```

---

## EXPORT OPTIONS

From Power BI Desktop:

**PDF Export:**
```
File → Export → Export to PDF
Choose dashboard pages
Save location
```

**PowerPoint Export:**
```
File → Export → Export to PowerPoint
Select pages
Creates presentation with images
```

**Data Export:**
```
Right-click visualization → Export Data
Creates CSV file
```

---

## NEXT STEPS

1. ✓ Create all 6 dashboards
2. ✓ Add all recommended visualizations
3. ✓ Configure interactivity & slicers
4. ✓ Apply formatting & branding
5. ✓ Test all filters & drill-throughs
6. ✓ Publish to Power BI Service
7. ✓ Share with stakeholders

---

**Total Setup Time:** 1-2 hours
**Complexity Level:** Beginner to Intermediate
**Support:** Refer to POWERBI_DASHBOARD_GUIDE.md for detailed formulas

