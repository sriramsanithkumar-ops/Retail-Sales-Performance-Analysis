# Retail-Sales-Performance-Analysis

## Overview

This project analyzes a retail sales dataset to identify sales trends, category performance, top product price points, and business insights.

## Objectives

- Clean and review the retail sales dataset
- Calculate total sales
- Analyze monthly sales trends
- Identify top-performing products
- Compare sales by product category
- Create charts and visualizations
- Summarize key business insights

## Dataset

The source dataset contains 1,000 retail transaction records with the following columns:

| Column | Description |
|---|---|
| Transaction ID | Unique identifier for each transaction |
| Date | Date of the transaction |
| Customer ID | Unique identifier for each customer |
| Gender | Customer gender |
| Age | Customer age |
| Product Category | Retail category: Beauty, Clothing, or Electronics |
| Quantity | Number of units purchased |
| Price per Unit | Selling price per unit |
| Total Amount | Total sales value of the transaction |

## Project Structure

```text
retail-sales-performance-analysis/
│
├── data/
│   ├── raw/
│   │   └── retail_sales_dataset.csv
│   └── processed/
│       └── cleaned_retail_sales_dataset.csv
│
├── analysis/
│   ├── monthly_sales_analysis.csv
│   ├── category_sales_analysis.csv
│   └── product_performance_analysis.csv
│
├── charts/
│   ├── monthly_sales_trend.png
│   ├── sales_by_category.png
│   └── top_products_by_sales.png
│
├── reports/
│   ├── sales_analysis_report.md
│   └── business_insights.md
│
├── retail_sales_analysis_builder.py
└── README.md
```

## Data Cleaning

The analysis process performs the following data-preparation steps:

1. Converts `Date` into a date format.
2. Converts sales, quantity, price, age, and transaction ID fields to numeric values.
3. Removes extra spaces from text values.
4. Removes exact duplicate rows.
5. Excludes records with missing required fields.
6. Excludes records with invalid quantity or negative sales values.
7. Adds calculated fields:
   - `Calculated Amount` = `Quantity × Price per Unit`
   - `Amount Check` = difference between the supplied total amount and calculated amount
   - `Month` = transaction month for monthly aggregation

## Analysis Scope

### Total Sales

Total sales are calculated by summing the `Total Amount` field across all cleaned transactions.

### Monthly Sales

Monthly sales are calculated by grouping transactions by month and aggregating:

- Total sales
- Number of transactions
- Units sold
- Month-over-month sales change

### Product Performance

The supplied dataset does not include individual product names or SKUs. Therefore, product performance is analyzed using:

- Product category
- Price per unit
- Sales revenue
- Transaction count
- Units sold

### Category Performance

Category analysis compares:

- Total sales
- Sales share
- Transactions
- Units sold
- Average transaction value

## Visualizations

The project includes the following charts:

1. **Monthly Sales Trend**  
   Shows changes in revenue by month.

2. **Sales by Product Category**  
   Compares total sales across Beauty, Clothing, and Electronics.

3. **Top Product Price Points by Sales**  
   Ranks the highest-performing category and price-per-unit combinations.

## Key Business Questions

This project helps answer:

- Which months generated the highest and lowest sales?
- Which product category contributes the most revenue?
- Which category and price-point combinations generate the most sales?
- How does sales performance vary throughout the year?
- Where should inventory and promotional efforts be prioritized?

## Key Limitations

The dataset does not contain:

- Individual product names or SKUs
- Product costs or profit margins
- Discounts
- Returns
- Store locations
- Sales channels
- Customer acquisition sources

As a result, this analysis focuses on **revenue and volume performance**, not profitability or channel attribution.


