# Power BI - QUICK REFERENCE CARD
## Customer Demand Forecasting Dashboard

---

## DATA CONNECTIONS

### SQLite Database Connection
```
Data Source: \tmp\Demand_Forecasting_Project\database\retail.db
Table: retail_sales
Records: 236
Columns: date, store_id, item_id, sales, price, promo, weekday, month
```

### CSV Imports
```
1. forecast_results.csv (48 rows)
   Columns: Actual_Sales, Predicted_Sales, Difference, 
            Abs_Error, Percentage_Error

2. feature_importance.csv (8 rows)
   Columns: Feature, Importance

3. model_metrics.csv (2 rows)
   Columns: Model, R2_Score, MAE, RMSE
```

---

## ESSENTIAL DAX FORMULAS

### COPY & PASTE READY

#### Sales Metrics
```dax
Total_Sales = SUM(retail_sales[sales])

Average_Sales = AVERAGE(retail_sales[sales])

Count_Transactions = COUNT(retail_sales[sales])

Max_Sale = MAX(retail_sales[sales])

Min_Sale = MIN(retail_sales[sales])
```

#### Store Metrics
```dax
Total_Stores = DISTINCTCOUNT(retail_sales[store_id])

Sales_Store_S001 = CALCULATE(SUM(retail_sales[sales]), retail_sales[store_id]="S001")

Sales_Store_S002 = CALCULATE(SUM(retail_sales[sales]), retail_sales[store_id]="S002")

Sales_Store_S003 = CALCULATE(SUM(retail_sales[sales]), retail_sales[store_id]="S003")

Best_Store = MAXX(VALUES(retail_sales[store_id]), [Total_Sales])
```

#### Product Metrics
```dax
Total_Products = DISTINCTCOUNT(retail_sales[item_id])

Sales_Item_I001 = CALCULATE(SUM(retail_sales[sales]), retail_sales[item_id]="I001")

Sales_Item_I002 = CALCULATE(SUM(retail_sales[sales]), retail_sales[item_id]="I002")

Sales_Item_I003 = CALCULATE(SUM(retail_sales[sales]), retail_sales[item_id]="I003")

Best_Product = MAXX(VALUES(retail_sales[item_id]), [Total_Sales])
```

#### Promotional Analysis
```dax
Sales_With_Promo = CALCULATE(SUM(retail_sales[sales]), retail_sales[promo]=1)

Sales_No_Promo = CALCULATE(SUM(retail_sales[sales]), retail_sales[promo]=0)

Promo_Count = CALCULATE(COUNT(retail_sales[sales]), retail_sales[promo]=1)

Promo_Percentage = DIVIDE([Promo_Count], [Count_Transactions]) * 100

Promo_Lift = DIVIDE([Sales_With_Promo] - [Sales_No_Promo], [Sales_No_Promo]) * 100

Avg_With_Promo = DIVIDE([Sales_With_Promo], [Promo_Count])

Avg_Without_Promo = DIVIDE([Sales_No_Promo], [Count_Transactions] - [Promo_Count])
```

#### Pricing Analysis
```dax
Avg_Price = AVERAGE(retail_sales[price])

Min_Price = MIN(retail_sales[price])

Max_Price = MAX(retail_sales[price])

Price_Range = [Max_Price] - [Min_Price]

Sales_Per_Dollar = DIVIDE([Total_Sales], SUM(retail_sales[price]))
```

#### Forecast Metrics
```dax
MAE = AVERAGE(forecast_results[Abs_Error])

MAPE = AVERAGE(forecast_results[Percentage_Error])

RMSE = SQRT(SUMX(forecast_results, forecast_results[Difference]^2) / 
      COUNT(forecast_results[Difference]))

R2_Score = TOPN(1, model_metrics, model_metrics[R2_Score], DESC)

Forecast_Accuracy = [R2_Score] * 100
```

#### Feature Importance
```dax
Top_Feature = MAXX(TOPN(1, feature_importance, [Importance]), 
                   feature_importance[Feature])

Top_Feature_Score = MAXX(TOPN(1, feature_importance, [Importance]), 
                         feature_importance[Importance])

Top_3_Features_Total = SUMX(TOPN(3, feature_importance, [Importance]), 
                           feature_importance[Importance])

Feature_Concentration = DIVIDE([Top_3_Features_Total], 
                              SUM(feature_importance[Importance])) * 100
```

#### Time-based Metrics
```dax
Sales_by_Month = CALCULATE([Total_Sales], DATESMTD(retail_sales[date]))

Sales_Previous_Month = CALCULATE([Total_Sales], 
                                DATEADD(retail_sales[date], -1, MONTH))

MoM_Growth = DIVIDE([Total_Sales] - [Sales_Previous_Month], 
                   [Sales_Previous_Month]) * 100

Avg_Daily_Sales = DIVIDE([Total_Sales], DISTINCTCOUNT(retail_sales[date]))

Days_with_Sales = DISTINCTCOUNT(retail_sales[date])
```

#### Statistical Metrics
```dax
Sales_Variance = VAR.P(retail_sales[sales])

Sales_StdDev = STDEVX.P(retail_sales, retail_sales[sales])

Coefficient_Variation = DIVIDE([Sales_StdDev], [Average_Sales])

Sales_Range = [Max_Sale] - [Min_Sale]

Quartile_1 = QUARTILE.INC(retail_sales[sales], 1)

Quartile_3 = QUARTILE.INC(retail_sales[sales], 3)
```

---

## VISUALIZATION QUICK SETUP

### Card (KPI)
```
Drag field → Aggregation: Sum/Average/Count
Format: Currency ($) or Percentage (%)
```

### Column Chart
```
X-Axis: Category field (store_id, item_id, month)
Y-Axis: Numeric field (sum/average)
Sort: By Y-axis value (descending)
```

### Line Chart
```
X-Axis: Date field (Date hierarchy - Month)
Y-Axis: Sales field (sum)
Legend: store_id (if comparing stores)
Trend line: Enable for trend analysis
```

### Scatter Plot
```
X-Axis: Actual_Sales
Y-Axis: Predicted_Sales
Legend: (optional)
Trend line: Linear (for accuracy check)
```

### Pie Chart
```
Legend: Category (store_id, item_id)
Values: Sum of sales
Show percentages: In legend
```

### Table
```
Rows: Dimension fields
Values: Numeric fields with aggregation
Sort: By any column
Conditional formatting: Color scale
```

### Slicer (Filter)
```
Field: store_id or date
Type: Dropdown or Between
Title: Select Store or Date Range
Apply to: All visuals or specific page
```

---

## COMMONLY USED FUNCTIONS

| Function | Purpose | Example |
|----------|---------|---------|
| SUM() | Total values | SUM(sales) |
| AVERAGE() | Mean value | AVERAGE(sales) |
| COUNT() | Count rows | COUNT(sales) |
| DISTINCTCOUNT() | Unique values | DISTINCTCOUNT(store_id) |
| CALCULATE() | Conditional sum | CALCULATE(SUM(sales), promo=1) |
| DIVIDE() | Safe division | DIVIDE(a, b, 0) |
| TOPN() | Top N items | TOPN(3, features, score) |
| MAXX() | Max value in group | MAXX(VALUES(store_id), sales) |
| FILTER() | Filter rows | FILTER(table, condition) |
| DATEADD() | Date offset | DATEADD(date, -1, MONTH) |
| IF() | Conditional logic | IF(condition, true_val, false_val) |
| AND() / OR() | Logical operators | AND(a=1, b=2) |

---

## FORMATTING QUICK REFERENCE

### Number Formats
```
Currency: $#,##0.00
Percentage: 0.00%
Whole Number: #,##0
Decimal: 0.00
Thousands: 0.0K (for 1000+ values)
```

### Data Type Conversions
```
To Date: Date/Time
To Currency: Decimal Number
To Text: Text
To Percentage: Decimal Number
To Whole: Whole Number
```

### Conditional Formatting
```
Background Color: Color scale (low=red, high=green)
Font Color: Data bar (value proportional length)
Icon Set: Traffic light (red/yellow/green)
```

---

## FILTER SHORTCUTS

### Common Filters
```
Top N Values: TOPN(N, field, measure)
Date Range: Between [Start Date] and [End Date]
Specific Values: field in {"value1", "value2"}
Greater Than: field > value
Contains Text: FIND(text, field) <> BLANK()
```

### Dynamic Filters
```
Current Month: DATESMTD(TODAY())
Current Year: DATESYTD(TODAY())
Last 30 Days: DATE >= TODAY()-30
Quarter: QUARTER(date) = QUARTER(TODAY())
```

---

## POWER QUERY TRANSFORMATIONS

### Common Steps
```
1. Change Type: Define column data types
2. Remove Duplicates: Eliminate duplicate rows
3. Filter Rows: Keep only relevant records
4. Add Column: Create calculated columns
5. Merge Queries: Combine multiple tables
6. Group By: Aggregate data
7. Sort: Order by column
```

### Example: Clean Sales Data
```
Home → New Source → Text/CSV → select file
In Power Query:
1. Change Type (sales = number)
2. Remove Duplicates (entire table)
3. Filter Rows (price > 0)
4. Add Column (Profit = sales - cost)
5. Load
```

---

## DASHBOARD DESIGN PRINCIPLES

```
✓ Rule of 3s: Group visuals in 3s
✓ Top to Bottom: Most important metrics at top
✓ Left to Right: Flow naturally
✓ Color Consistency: Use 3-5 colors max
✓ Labels Clear: Every chart has title
✓ Units Visible: $ or % clearly shown
✓ White Space: Don't overcrowd
✓ Mobile Ready: Test on small screens
```

---

## TYPICAL QUESTIONS ANSWERED

### Sales Performance
```
Q: What are total sales?
A: Use [Total_Sales] card

Q: Which store performs best?
A: Column chart with sales by store_id (sort desc)

Q: Are sales growing?
A: Line chart with date trend + trend line

Q: What products sell most?
A: Top 3 items by quantity/value
```

### Forecast Accuracy
```
Q: How accurate is model?
A: Show R² Score (0.40 = 40% accurate)

Q: What's average error?
A: Show MAE (Mean Absolute Error in $)

Q: How are predictions distributed?
A: Scatter plot (ideal = diagonal line)

Q: Which model is better?
A: Compare RF vs XGB metrics
```

### Promotions
```
Q: Do promos increase sales?
A: [Promo_Lift] (% increase)

Q: What % has promos?
A: [Promo_Percentage] card

Q: How much from promos?
A: [Sales_With_Promo] vs [Sales_No_Promo]
```

### Features
```
Q: What predicts sales best?
A: Top feature (typically price)

Q: How many features matter?
A: Feature importance bar chart

Q: 80/20 rule - which features?
A: Top 3 features = ~95% importance
```

---

## EXPORT FOR PRESENTATION

### To PowerPoint
```
File → Export → Export to PowerPoint
Selects current page
Creates slide with image + data
Good for C-level presentations
```

### To PDF
```
File → Export → Export to PDF
Selects all pages or current
Creates printable document
Good for reports/archives
```

### To Excel
```
Right-click chart → Export data
Creates CSV or Excel file
Good for further analysis
```

---

## PERFORMANCE CHECKLIST

Before publishing:
```
☐ All visuals have titles
☐ All numbers formatted (currency/%)
☐ Colors consistent with theme
☐ No blank data points
☐ Filters work correctly
☐ Mobile view tested
☐ Page load time < 5 seconds
☐ Calculations verified
☐ Data refresh working
☐ Team can access
```

---

## KEYBOARD SHORTCUTS

| Shortcut | Action |
|----------|--------|
| Ctrl+S | Save report |
| Ctrl+A | Select all visuals |
| Ctrl+R | Refresh data |
| Ctrl+Q | Exit |
| Delete | Remove selected visual |
| Tab | Move to next visual |
| Ctrl+C | Copy visual |
| Ctrl+V | Paste visual |

---

## FILE LOCATIONS FOR REFERENCE

```
SQLite Database:
  \tmp\Demand_Forecasting_Project\database\retail.db

Output CSVs:
  \tmp\Demand_Forecasting_Project\outputs\

Saved Report:
  \tmp\Demand_Forecasting_Project\[ReportName].pbix

Power BI Documentation:
  C:\Users\[YourName]\Documents\Power BI Desktop
```

---

## QUICK TROUBLESHOOTING

| Problem | Solution |
|---------|----------|
| Data not loading | Check file path, refresh, reopen |
| Slow dashboard | Reduce rows, use aggregates, close other apps |
| Formula errors | Check syntax, verify field names, data types |
| Blank visuals | Verify data exists, check filters, refresh |
| Colors wrong | Format → Colors, select palette |
| Text cut off | Expand visual, reduce font size |

---

## NEXT ACTIONS

1. Open Power BI Desktop
2. Follow POWERBI_SETUP_INSTRUCTIONS.md
3. Import 4 data sources
4. Create 6 dashboards using above templates
5. Test all filters and interactions
6. Save as "Demand_Forecasting_Dashboard.pbix"
7. Publish to Power BI Service
8. Share with team

---

**Quick Ref Version: 1.0**
**Last Updated: 2026-06-05**
**Time to Master: 2-4 hours**

For detailed guides, see:
- POWERBI_DASHBOARD_GUIDE.md (complete templates)
- POWERBI_SETUP_INSTRUCTIONS.md (step-by-step)
