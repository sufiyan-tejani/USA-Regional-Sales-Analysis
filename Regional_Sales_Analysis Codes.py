# Project Name - USA Regional Sales Analysis
#Project Summary
#This EDA notebook dives into Acme Co.’s 2014–2018 USA sales dataset through: 
#Data Profiling & Cleaning: Verified schema, handled missing budgets, and corrected data types.
#Univariate & Bivariate Analysis: Explored distributions (revenue, margin, unit price), product/channel/region breakdowns, and customer segments.
#Trend & Seasonality: Charted monthly and yearly sales patterns, highlighting recurring surges and dips.
#Outlier Detection: Identified extreme transactions at both ends of the revenue and unit-price spectra.
#Correlation & Segmentation: Assessed relationships between key metrics and clustered customers by revenue vs. profit margin.

#Problem Statement:
#Analyze Acme Co.’s 2014–2018 sales data to identify key revenue and profit drivers across products, channels, and regions; uncover seasonal trends and outliers; 
#and align performance against budgets. Use these insights to optimize pricing, promotions, and market expansion for sustainable growth and reduced concentration risk.

#Objective:
#Deliver actionable insights from Acme Co.’s 2014–2018 sales data to:
#- Identify top-performing products, channels, and regions driving revenue and profit  
#- Uncover seasonal trends and anomalies for optimized planning  
#- Spot pricing and margin risks from outlier transactions  
#- Inform pricing, promotion, and market-expansion strategies  
#These findings will guide the design of a Power BI dashboard to support strategic decision-making and sustainable growth.

#Setup and Configuration:
# 1: Important Libraries:

# Data handling
import pandas as pd
import numpy as np

# Visualization
import matplotlib.pyplot as plt
import seaborn as sns

#Data Ingestion:
sheets=pd.read_excel("Regional Sales Dataset.xlsx",sheet_name=None)
print(sheets)

# Assign to named DataFrames
#2: Load Data:

df_sales=sheets['Sales Orders']
df_customers=sheets['Customers']
df_products=sheets['Products']
df_regions=sheets['Regions']
df_state_reg=sheets['State Regions']
df_budgets=sheets['2017 Budgets']

#Data Profiling/Initial Inspection:
#2.1: Quick Shape Overview:
print("df_sales shape:", (df_sales.shape))
print("df_customers shape:", (df_customers.shape))
print("df_products shape:", (df_products.shape))
print("df_regions shape:", (df_regions.shape))
print("df_state_reg shape:", (df_state_reg.shape))
print("df_budgets shape:", (df_budgets.shape))

#3: DATA EXPLORATION / OVERVIEW
#3.1: Quick look
df_sales.head()

# 🔍 2.x — QUICK VIEW OF ALL RAW DATAFRAMES
# -----------------------------------------
# Print first few rows for each sheet

print("\n— df_sales head —")
print(df_sales.head())
print()

print("\n— df_customers head —")
print(df_customers.head())
print()

print("\n— df_products head —")
print(df_products.head())
print()

print("\n— df_regions head —")
print(df_regions.head())
print()

print("\n— df_state_reg head —")
print(df_state_reg.head())
print()

print("\n— df_budgets head —")
print(df_budgets.head())

# The first row of df_state_reg contains the real column names.
new_header        = df_state_reg.iloc[0]      # grab the first row
df_state_reg.columns = new_header             # set columns
df_state_reg       = df_state_reg[1:].reset_index(drop=True)  # drop header row and reset

print(df_state_reg.head(5))

# Checking duplicate values
len(df_sales) == len(df_sales.drop_duplicates())

print(df_sales.isnull().sum())
print(df_customers.isnull().sum())
print(df_products.isnull().sum())
print(df_regions.isnull().sum())
print(df_state_reg.isnull().sum())
print(df_budgets.isnull().sum())

#Data Cleaning & Wrangling:
#4: DATA WRANGLING & MERGING
# 4.1 Merge with Customers
df = df_sales.merge(df_customers,how='left',left_on='Customer Name Index',right_on='Customer Index')

# 4.2 Merge with Products
df = df.merge(df_products,how='left',left_on='Product Description Index',right_on='Index')

# 4.3 Merge with Regions
df = df.merge(df_regions,how='left',left_on='Delivery Region Index',right_on='id')

# 4.4 Merge with State Regions
df = df.merge(df_state_reg[["State Code","Region"]],how='left',left_on='state_code',right_on='State Code')

# 4.5 Merge with Budgets
df = df.merge(df_budgets,how='left',on='Product Name')

# 4.6 Clean up redundant columns
cols_to_drop = ['Customer Index', 'Index', 'id', 'State Code',# add any auto-generated cols you don't need
                ]

df = df.drop(columns=cols_to_drop, errors='ignore')

df.head()

# Convert all column names to lowercase for consistency and easier access
df.columns = df.columns.str.lower()

# Display the updated list of column names
df.columns.values

# 4.x — DROP UNNECESSARY COLUMNS & RENAME FOR CLARITY (with Region)
# ------------------------------------------------------------------

# 1) List only the columns you want to KEEP, now including the broader 'region'
cols_to_keep = [
    'ordernumber',        # unique order ID
    'orderdate',          # date when the order was placed
    'customer names',     # customer who placed the order
    'channel',            # sales channel (e.g., Wholesale, Distributor)
    'product name',       # product purchased
    'order quantity',     # number of units ordered
    'unit price',         # price per unit
    'line total',         # revenue for this line item (qty × unit_price)
    'total unit cost',    # company’s cost for this line item
    'state_code',         # two-letter state code
    'state',              # full state name
    'region',             # broader U.S. region (e.g., South, West)
    'latitude',           # latitude of delivery city
    'longitude',          # longitude of delivery city
    '2017 budgets'        # budget target for this product in 2017
]

# Subset the DataFrame to only these columns
df = df[cols_to_keep]

# 2) Rename to more Pythonic / self-explanatory names, including region
df = df.rename(columns={
    'ordernumber'      : 'order_number',   # snake_case for consistency
    'orderdate'        : 'order_date',     # date of the order
    'customer names'   : 'customer_name',  # customer who placed it
    'product name'     : 'product_name',   # product sold
    'order quantity'   : 'quantity',       # units sold
    'unit price'       : 'unit_price',     # price per unit in USD
    'line total'       : 'revenue',        # revenue for the line item
    'total unit cost'  : 'cost',           # cost for the line item
    'state_code'       : 'state',          # two-letter state code
    'state'            : 'state_name',     # full state name
    'region'           : 'us_region',      # broader U.S. region
    'latitude'         : 'lat',            # latitude (float)
    'longitude'        : 'lon',            # longitude (float)
    '2017 budgets'     : 'budget'          # 2017 budget target (float)
})

# Display the cleaned DataFrame structure
df.head()

# Blank out budgets for non-2017 orders
df.loc[df['order_date'].dt.year != 2017, 'budget'] = pd.NA

# Inspect
df[['order_date','product_name','revenue','budget']].head(10)

df.info()

# Check for missing values in each column of the dataset
df.isnull().sum()

# 1. Calculate total cost for each line item
df['total_cost'] = df['quantity'] * df['cost']

# 2. Calculate profit as revenue minus total_cost
df['profit'] = df['revenue'] - df['total_cost']

# 3. Calculate profit margin as a percentage
df['profit_margin_pct'] = (df['profit'] / df['revenue']) * 100

# 4. Extract full month name from order_date for labeling (e.g., 'January', 'February')
df['order_month_name'] = df['order_date'].dt.month_name()

# 5. Extract month number from order_date for correct sorting (1–12)
df['order_month_num'] = df['order_date'].dt.month

# 6. (Optional) Display the updated DataFrame
df

#Exploratory Data Analysis(EDA):
#1: Monthly sales trend overtime:
#Goal: Track revenue trends over time to detect seasonality or sales spikes
#Chart: Line chart
#EDA Type: Temporal (time series)
#Structure: Line with markers to highlight monthly revenue points clearly

# Convert order_date to monthly period (e.g., 2022-01, 2022-02)
df['order_month'] = df['order_date'].dt.to_period('M')

# Calculate total revenue for each month
monthly_sales = df.groupby('order_month')['revenue'].sum()

# Set figure size for clarity
plt.figure(figsize=(15,4))

# Plot the monthly sales trend with circle markers and navy line
monthly_sales.plot(marker='o', color='navy')

# Scale y-axis values to millions for readability
from matplotlib.ticker import FuncFormatter
formatter = FuncFormatter(lambda x, pos: f'{x/1e6:.1f}M')
plt.gca().yaxis.set_major_formatter(formatter)

# Add title and axis labels
plt.title('Monthly Sales Trend')
plt.xlabel('Month')
plt.ylabel('Total Revenue (Millions)')

# Rotate x-axis labels for better readability
plt.xticks(rotation=45)

# Adjust layout to prevent clipping
plt.tight_layout()
plt.show()

#INSIGHTS:
#Sales consistently cycle between \$24 M and \$26 M, with clear peaks in late spring to early summer (May–June) and troughs each January.  
#The overall trend remains stable year over year, reflecting a reliable seasonal demand pattern.  
#However, the sharp revenue drop in early 2017 stands out as an outlier, warranting closer investigation into potential causes such as market disruptions or 
#mistimed promotions.  

#2: Monthly Sales Trend (All Years Combined)
#Goal: Highlight overall seasonality patterns by aggregating sales across all years for each calendar month
#Chart: Line chart
#EDA Type: Temporal (time series)
#Structure: Line with markers, months ordered January to December based on month number

# 1. Filter out any 2018 orders
df_ = df[df['order_date'].dt.year != 2018]   # exclude any partial-year data (i.e., January and February of 2018) so that the monthly totals aren’t skewed by an
#incomplete year.
#I create df_ so I don’t alter the original df, preserving it intact for other analyses while filtering just for this chart.


# 2. Group by month number and month name, sum revenue, then sort by month number
monthly_sales = (df_.groupby(['order_month_num', 'order_month_name'])['revenue'].sum().sort_index())

# 3. Plot setup
from matplotlib.ticker import FuncFormatter

plt.figure(figsize=(13, 4))
plt.plot(
    monthly_sales.index.get_level_values(1),  # X-axis: month names
    monthly_sales.values,                     # Y-axis: total revenue
    marker='o',                                # circle markers
    color='navy'                               # line color
)

# 4. Scale y-axis values to millions for readability
formatter = FuncFormatter(lambda x, pos: f'{x/1e6:.1f}M')
plt.gca().yaxis.set_major_formatter(formatter)

# 5. Add title and axis labels
plt.title('Overall Monthly Sales Trend (Excluding 2018)')
plt.xlabel('Month')
plt.ylabel('Total Revenue (Millions)')

# 6. Rotate x-axis labels for readability
plt.xticks(rotation=45)

# 7. Adjust layout to prevent clipping
plt.tight_layout()

# 8. Display the plot
plt.show()

#INSIGHTS:
#Across all years, January begins strong with roughly \$99 M, followed by a steep decline through April’s low point (≈\$95 M).
#Sales rebound in May and August (≈\$102 M) before settling into a plateau of \$99–101 M from September to December.
#This pattern reveals a strong post–New Year surge, a spring dip, and a mid–summer bump each calendar year.

#3: Top 10 Products by Revenue (in Millions)
#Goal: Identify the highest-grossing products to focus marketing and inventory efforts
#Chart: Horizontal bar chart
#EDA Type: Univariate
#Structure: Bars sorted descending to show top 10 products with revenue scaled in millions

# Calculate total revenue for each product and convert values to millions
top_prod = df.groupby('product_name')['revenue'].sum() / 1_000_000

# Select the top 10 products by revenue
top_prod = top_prod.nlargest(10)

# Set the figure size for clarity
plt.figure(figsize=(9, 4))

# Plot a horizontal bar chart: x-axis as revenue in millions, y-axis as product names
sns.barplot(
    x=top_prod.values,    # X-axis: revenue values in millions
    y=top_prod.index,     # Y-axis: product names
    palette='viridis'     # Color palette for bars
)

# Add title and axis labels
plt.title('Top 10 Products by Revenue (in Millions)')  # Main title
plt.xlabel('Total Revenue (in Millions)')              # X-axis label
plt.ylabel('Product Name')                             # Y-axis label

# Adjust layout to prevent overlapping elements
plt.tight_layout()

# Display the plot
plt.show()

#INSIGHTS:
#Products 26 and 25 pull away at \$118 M and \$110 M, with a sharp drop to \$78 M for Product 13 and a tight mid-pack at \$68–\$75 M.  
#The bottom four cluster at \$52–\$57 M, highlighting similar constraints.  
#Focus on growth pilots for the mid-tier and efficiency gains for the lower earners to drive significant lifts.  

#4: Top 10 Products by Avg Profit Margin
#Goal: Compare average profitability across products to identify high-margin items
#Chart: Horizontal bar chart
#EDA Type: Univariate
#Structure: Bars sorted descending to show top 10 products with average profit margin values

# Compute average profit per product and take the top 10
top_margin = (
    df.groupby('product_name')['profit']
      .mean()                        # Calculate mean profit for each product
      .sort_values(ascending=False)  # Sort from highest to lowest average profit
      .head(10)                      # Keep only the top 10 products
)

# Set the figure size for clarity
plt.figure(figsize=(9, 4))

# Plot a horizontal bar chart
sns.barplot(
    x=top_margin.values,    # X-axis: average profit values
    y=top_margin.index,     # Y-axis: product names
    palette='viridis'       # Color palette for the bars
)

# Add title and axis labels
plt.title('Top 10 Products by Avg Profit Margin')  # Chart title
plt.xlabel('Average Profit Margin (USD)')          # X-axis label
plt.ylabel('Product Name')                         # Y-axis label

# Adjust layout to prevent clipping and show the plot
plt.tight_layout()
plt.show()

#INSIGHTS:
#Products 18 and 28 lead with average profit margins of approximately \$8.0–8.3 K, followed closely by Product 5 and Product 11 around \$7.9–8.0 K.
#Mid-tier performers like Products 12, 26, and 21 cluster in the \$7.7–7.8 K range, while the bottom tier (Products 4, 16, and 1) fall between \$7.4–7.6 K.
#Focusing on margin optimization strategies from top performers may help elevate overall product profitability.

#5: Sales by Channel (Pie Chart)
#Goal: Show distribution of total sales across channels to identify dominant sales routes
#Chart: Pie chart
#EDA Type: Univariate
#Structure: Pie segments with percentage labels, colors for clarity, start angle adjusted

# Group revenue by sales channel and sort descending
chan_sales = df.groupby('channel')['revenue'].sum().sort_values(ascending=False)

# Set figure size for the pie chart
plt.figure(figsize=(5, 5))

# Plot pie chart with percentage labels and a defined start angle
plt.pie(
    chan_sales.values,                   # Data: revenue values per channel
    labels=chan_sales.index,             # Labels: channel names
    autopct='%1.1f%%',                   # Display percentages with one decimal
    startangle=140,                      # Rotate chart so first slice starts at 140 degrees
    colors=sns.color_palette('coolwarm') # Color palette for slices
)

# Add title for context
plt.title('Total Sales by Channel')

# Adjust layout to ensure everything fits well
plt.tight_layout()

# Display the chart
plt.show()

#INSIGHTS:
#Wholesale accounts for 54 % of sales, with distributors at ~31 % and exports at ~15 %, underscoring reliance on domestic bulk channels.  
#To diversify revenue and mitigate concentration risk, prioritize expanding export initiatives—through targeted overseas marketing and strategic partner relationships.

#6: Average Order Value (AOV) Distribution  
#Goal: Understand distribution of order values to identify typical spending levels and outliers
#Chart: Histogram
#EDA Type: Univariate
#Structure: Histogram with 50 bins, colored bars with edge highlights to show frequency of order values

# Calculate the total revenue for each order to get the order value
aov = df.groupby('order_number')['revenue'].sum()

# Set the figure size for better visibility
plt.figure(figsize=(12, 4))

# Plot a histogram of order values
plt.hist(
    aov,               # Data: list of order values
    bins=50,           # Number of bins to group order values
    color='skyblue',   # Fill color of the bars
    edgecolor='black'  # Outline color of the bars
)

# Add title and axis labels for context
plt.title('Distribution of Average Order Value')
plt.xlabel('Order Value (USD)')
plt.ylabel('Number of Orders')

# Adjust layout to prevent clipping
plt.tight_layout()

# Show the plot
plt.show()

#INSIGHTS:
#The order‐value distribution is heavily right‐skewed, with most orders clustering between \$20 K and \$120 K and a pronounced mode around \$50 K–\$60 K.  
#A long tail of high-value transactions extends up toward \$400 K–\$500 K, but these large orders represent only a small share of total volume.  

#7: Profit Margin % vs. Unit Price
#Goal: Examine relationship between unit price and profit margin percentage across orders
#Chart: Scatter plot
#EDA Type: Bivariate
#Structure: Scatter points with transparency to show data density

# Calculate profit margin percentage for each record
df['profit_margin_pct'] = (df['profit'] / df['revenue']) * 100

# Set the figure size for clarity
plt.figure(figsize=(6,4))

# Plot unit price vs. profit margin percentage
plt.scatter(
    df['unit_price'],            # X-axis: unit price in USD
    df['profit_margin_pct'],     # Y-axis: profit margin percentage
    alpha=0.6,                   # Transparency level for overlapping points
    color='green'                # Point color
)

# Add title and axis labels
plt.title('Profit Margin % vs. Unit Price')  # Chart title
plt.xlabel('Unit Price (USD)')                # X-axis label
plt.ylabel('Profit Margin (%)')               # Y-axis label

# Adjust layout to prevent clipping
plt.tight_layout()

# Display the plot
plt.show()

#INSIGHTS:
#Profit margins are concentrated between ~18% and 60%, with no clear correlation to unit price, which spans from near \$0 to over \$6,500.
#Dense horizontal bands indicate consistent margin tiers across a wide price spectrum, reflecting uniform pricing strategies.
#Outliers below 18% at both low and high price points may signal cost inefficiencies or pricing issues worth deeper investigation.

#Saving Pre-Processed Dataframe:
print(df)
# Export Final DataFrame to CSV
df.to_excel("Sales_data.xlsx", index=False)