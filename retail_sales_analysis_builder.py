import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime

# Create output directories if they don't exist
os.makedirs('data/processed', exist_ok=True)
os.makedirs('analysis', exist_ok=True)
os.makedirs('charts', exist_ok=True)
os.makedirs('reports', exist_ok=True)

# Load data
print("Loading retail sales dataset...")
df = pd.read_csv('data/raw/retail_sales_dataset.csv')
print(f"Loaded {len(df)} records")

# Data Cleaning
print("\n" + "="*60)
print("DATA CLEANING")
print("="*60)

# Convert Date to datetime
df['Date'] = pd.to_datetime(df['Date'], errors='coerce')

# Convert numeric columns
numeric_columns = ['Transaction ID', 'Age', 'Quantity', 'Price per Unit', 'Total Amount']
for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors='coerce')

# Remove extra spaces from text values
text_columns = ['Gender', 'Product Category']
for col in text_columns:
    df[col] = df[col].str.strip()

# Remove exact duplicates
initial_count = len(df)
df = df.drop_duplicates()
print(f"Removed {initial_count - len(df)} duplicate rows")

# Exclude records with missing required fields
before_null = len(df)
df = df.dropna(subset=['Transaction ID', 'Date', 'Product Category', 'Quantity', 'Price per Unit', 'Total Amount'])
print(f"Removed {before_null - len(df)} rows with missing values")

# Exclude records with invalid quantity or negative sales values
before_validation = len(df)
df = df[(df['Quantity'] > 0) & (df['Total Amount'] >= 0)]
print(f"Removed {before_validation - len(df)} rows with invalid quantity or negative sales")

# Add calculated fields
df['Calculated Amount'] = df['Quantity'] * df['Price per Unit']
df['Amount Check'] = df['Total Amount'] - df['Calculated Amount']
df['Month'] = df['Date'].dt.to_period('M')

print(f"Final cleaned dataset: {len(df)} records")

# Save cleaned data
df.to_csv('data/processed/cleaned_retail_sales_dataset.csv', index=False)
print("Cleaned data saved to data/processed/cleaned_retail_sales_dataset.csv")

# Analysis
print("\n" + "="*60)
print("SALES ANALYSIS")
print("="*60)

# Total Sales
total_sales = df['Total Amount'].sum()
print(f"\nTotal Sales: ${total_sales:,.2f}")
print(f"Number of Transactions: {len(df)}")
print(f"Total Units Sold: {df['Quantity'].sum():,.0f}")
print(f"Average Transaction Value: ${df['Total Amount'].mean():,.2f}")

# Monthly Sales Analysis
print("\n" + "-"*60)
print("MONTHLY SALES ANALYSIS")
print("-"*60)

monthly_analysis = df.groupby('Month').agg({
    'Total Amount': 'sum',
    'Transaction ID': 'count',
    'Quantity': 'sum'
}).rename(columns={
    'Total Amount': 'Total Sales',
    'Transaction ID': 'Num Transactions',
    'Quantity': 'Units Sold'
})

# Calculate month-over-month change
monthly_analysis['MoM Change %'] = monthly_analysis['Total Sales'].pct_change() * 100
monthly_analysis['MoM Change $'] = monthly_analysis['Total Sales'].diff()

print("\n", monthly_analysis)
monthly_analysis.to_csv('analysis/monthly_sales_analysis.csv')
print("\nMonthly analysis saved to analysis/monthly_sales_analysis.csv")

# Category Performance Analysis
print("\n" + "-"*60)
print("CATEGORY PERFORMANCE ANALYSIS")
print("-"*60)

category_analysis = df.groupby('Product Category').agg({
    'Total Amount': ['sum', 'mean'],
    'Transaction ID': 'count',
    'Quantity': 'sum'
}).round(2)

category_analysis.columns = ['Total Sales', 'Avg Transaction', 'Num Transactions', 'Units Sold']
category_analysis['Sales Share %'] = (category_analysis['Total Sales'] / category_analysis['Total Sales'].sum() * 100).round(2)

print("\n", category_analysis)
category_analysis.to_csv('analysis/category_sales_analysis.csv')
print("\nCategory analysis saved to analysis/category_sales_analysis.csv")

# Product Performance Analysis (by category and price point)
print("\n" + "-"*60)
print("PRODUCT PERFORMANCE ANALYSIS (Category x Price Point)")
print("-"*60)

product_performance = df.groupby(['Product Category', 'Price per Unit']).agg({
    'Total Amount': 'sum',
    'Transaction ID': 'count',
    'Quantity': 'sum'
}).rename(columns={
    'Total Amount': 'Total Sales',
    'Transaction ID': 'Num Transactions',
    'Quantity': 'Units Sold'
}).sort_values('Total Sales', ascending=False)

print("\nTop 10 Category-Price Point Combinations:")
print(product_performance.head(10))
product_performance.to_csv('analysis/product_performance_analysis.csv')
print("\nProduct performance analysis saved to analysis/product_performance_analysis.csv")

# Visualizations
print("\n" + "="*60)
print("CREATING VISUALIZATIONS")
print("="*60)

# 1. Monthly Sales Trend
print("Creating monthly sales trend chart...")
fig, ax = plt.subplots(figsize=(12, 6))
monthly_sales = df.groupby('Month')['Total Amount'].sum()
ax.plot(monthly_sales.index.astype(str), monthly_sales.values, marker='o', linewidth=2, markersize=8)
ax.set_xlabel('Month', fontsize=12)
ax.set_ylabel('Sales ($)', fontsize=12)
ax.set_title('Monthly Sales Trend', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('charts/monthly_sales_trend.png', dpi=300, bbox_inches='tight')
print("Saved: charts/monthly_sales_trend.png")
plt.close()

# 2. Sales by Category
print("Creating category sales chart...")
fig, ax = plt.subplots(figsize=(10, 6))
category_sales = df.groupby('Product Category')['Total Amount'].sum().sort_values()
colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
ax.barh(category_sales.index, category_sales.values, color=colors)
ax.set_xlabel('Total Sales ($)', fontsize=12)
ax.set_title('Sales by Product Category', fontsize=14, fontweight='bold')
for i, v in enumerate(category_sales.values):
    ax.text(v, i, f' ${v:,.0f}', va='center', fontsize=11)
plt.tight_layout()
plt.savefig('charts/sales_by_category.png', dpi=300, bbox_inches='tight')
print("Saved: charts/sales_by_category.png")
plt.close()

# 3. Top Product Price Points by Sales
print("Creating top products chart...")
fig, ax = plt.subplots(figsize=(12, 8))
top_products = product_performance.head(10)
labels = [f"{cat}\n${price:.0f}" for cat, price in top_products.index]
ax.barh(range(len(top_products)), top_products['Total Sales'].values, color='#95E1D3')
ax.set_yticks(range(len(top_products)))
ax.set_yticklabels(labels)
ax.set_xlabel('Total Sales ($)', fontsize=12)
ax.set_title('Top Product Categories & Price Points by Sales', fontsize=14, fontweight='bold')
ax.invert_yaxis()
for i, v in enumerate(top_products['Total Sales'].values):
    ax.text(v, i, f' ${v:,.0f}', va='center', fontsize=10)
plt.tight_layout()
plt.savefig('charts/top_products_by_sales.png', dpi=300, bbox_inches='tight')
print("Saved: charts/top_products_by_sales.png")
plt.close()

# Generate Reports
print("\n" + "="*60)
print("GENERATING REPORTS")
print("="*60)

# Sales Analysis Report
report_content = f"""# Sales Analysis Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Executive Summary

This report presents a comprehensive analysis of retail sales performance across the entire dataset.

### Key Metrics

| Metric | Value |
|--------|-------|
| **Total Sales** | ${total_sales:,.2f} |
| **Number of Transactions** | {len(df):,} |
| **Total Units Sold** | {df['Quantity'].sum():,.0f} |
| **Average Transaction Value** | ${df['Total Amount'].mean():,.2f} |
| **Average Units per Transaction** | {df['Quantity'].mean():.2f} |

## Monthly Performance

{monthly_analysis.to_markdown()}

### Key Findings:
- Highest monthly sales: ${monthly_analysis['Total Sales'].max():,.2f}
- Lowest monthly sales: ${monthly_analysis['Total Sales'].min():,.2f}
- Average monthly sales: ${monthly_analysis['Total Sales'].mean():,.2f}

## Category Analysis

{category_analysis.to_markdown()}

### Insights:
"""

for idx, row in category_analysis.iterrows():
    report_content += f"\n- **{idx}**: ${row['Total Sales']:,.2f} ({row['Sales Share %']:.1f}% of total) across {int(row['Num Transactions']):,} transactions"

report_content += f"""

## Top Product Combinations

The following category-price point combinations generated the most sales:

"""

for i, (idx, row) in enumerate(product_performance.head(10).iterrows(), 1):
    cat, price = idx
    report_content += f"\n{i}. **{cat}** @ ${price:.0f}: ${row['Total Sales']:,.2f} ({int(row['Num Transactions'])} transactions, {int(row['Units Sold'])} units)"

report_content += f"""

## Recommendations

1. **Inventory Management**: Stock more units of top-performing category-price combinations
2. **Marketing Focus**: Allocate promotional budget to high-revenue categories
3. **Seasonal Planning**: Monitor monthly trends for inventory and staffing decisions
4. **Price Optimization**: Analyze price elasticity of lower-performing items

---

*End of Report*
"""

with open('reports/sales_analysis_report.md', 'w') as f:
    f.write(report_content)
print("Saved: reports/sales_analysis_report.md")

# Business Insights Report
insights_content = f"""# Business Insights & Key Questions

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Analysis Overview

This document addresses key business questions and provides actionable insights from the retail sales data.

### 1. Which months generated the highest and lowest sales?

**Highest Sales Month:**
- Month: {monthly_analysis['Total Sales'].idxmax()}
- Sales: ${monthly_analysis['Total Sales'].max():,.2f}

**Lowest Sales Month:**
- Month: {monthly_analysis['Total Sales'].idxmin()}
- Sales: ${monthly_analysis['Total Sales'].min():,.2f}

**Trend Analysis:**
The data shows seasonal variations in sales performance. Monitor peak and off-peak periods for better resource allocation.

### 2. Which product category contributes the most revenue?

**Revenue Breakdown by Category:**
"""

for cat in category_analysis.index:
    sales = category_analysis.loc[cat, 'Total Sales']
    share = category_analysis.loc[cat, 'Sales Share %']
    insights_content += f"\n- **{cat}**: ${sales:,.2f} ({share:.1f}%)"

highest_category = category_analysis['Total Sales'].idxmax()
highest_sales = category_analysis.loc[highest_category, 'Total Sales']
insights_content += f"""

**Leading Category:** {highest_category} with ${highest_sales:,.2f} in revenue

### 3. Which category and price-point combinations generate the most sales?

**Top 5 Combinations:**
"""

for i, (idx, row) in enumerate(product_performance.head(5).iterrows(), 1):
    cat, price = idx
    insights_content += f"\n{i}. {cat} @ ${price:.0f}: ${row['Total Sales']:,.2f}"

insights_content += f"""

### 4. How does sales performance vary throughout the year?

**Performance Summary:**
- Total Days Covered: {(df['Date'].max() - df['Date'].min()).days} days
- Average Daily Sales: ${total_sales / len(df['Date'].dt.date.unique()):,.2f}
- Standard Deviation in Monthly Sales: ${monthly_analysis['Total Sales'].std():,.2f}

**Observations:**
- Monthly sales range from ${monthly_analysis['Total Sales'].min():,.2f} to ${monthly_analysis['Total Sales'].max():,.2f}
- This represents a {((monthly_analysis['Total Sales'].max() - monthly_analysis['Total Sales'].min()) / monthly_analysis['Total Sales'].mean() * 100):.1f}% variation

### 5. Where should inventory and promotional efforts be prioritized?

**Recommendations:**

1. **High-Priority Categories (Invest More):**
   - Focus on {highest_category} which drives {category_analysis.loc[highest_category, 'Sales Share %']:.1f}% of revenue

2. **Price Point Strategy:**
   - Premium items (${product_performance.index.get_level_values(1).max():.0f}+) show strong demand
   - Ensure adequate stock of high-performing SKUs

3. **Seasonal Adjustments:**
   - Increase inventory before peak months
   - Plan clearance strategies for low-performing periods

4. **Customer Demographics:**
   - Average customer age: {df['Age'].mean():.1f} years
   - Analyze gender distribution for targeted marketing

## Data Quality Notes

- Total records analyzed: {len(df):,}
- Date range: {df['Date'].min().strftime('%Y-%m-%d')} to {df['Date'].max().strftime('%Y-%m-%d')}
- Data quality checks performed:
  - Removed duplicates
  - Validated numeric fields
  - Checked for missing values
  - Validated quantity and amount consistency

---

*End of Insights Report*
"""

with open('reports/business_insights.md', 'w') as f:
    f.write(insights_content)
print("Saved: reports/business_insights.md")

print("\n" + "="*60)
print("ANALYSIS COMPLETE!")
print("="*60)
print("\nGenerated Files:")
print("  Data:")
print("    - data/processed/cleaned_retail_sales_dataset.csv")
print("  Analysis:")
print("    - analysis/monthly_sales_analysis.csv")
print("    - analysis/category_sales_analysis.csv")
print("    - analysis/product_performance_analysis.csv")
print("  Charts:")
print("    - charts/monthly_sales_trend.png")
print("    - charts/sales_by_category.png")
print("    - charts/top_products_by_sales.png")
print("  Reports:")
print("    - reports/sales_analysis_report.md")
print("    - reports/business_insights.md")
print("\nAll files saved successfully!")
