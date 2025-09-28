import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

# =============================================================================
# STREAMLIT PAGE CONFIGURATION
# =============================================================================
# Set the page title and layout for a wide, dashboard-like view
st.set_page_config(page_title="Crypto Dashboard", layout="wide")
st.title("Cryptocurrency Market Dashboard")  # Main header

# =============================================================================
# LOAD DATA FROM SQLITE DATABASE
# =============================================================================
# Connect to SQLite database and read the full crypto_data table
# Using a local SQLite DB for simplicity and portability
conn = sqlite3.connect("market_data.db")
df = pd.read_sql("SELECT * FROM crypto_data", conn)
conn.close()

# Ensure 'date' column is in datetime format for filtering and plotting
df['date'] = pd.to_datetime(df['date'], errors='coerce')

# Early exit if database is empty
if df.empty:
    st.warning("No data available. Run the ETL first.")
    st.stop()

# =============================================================================
# FILTERING INTERFACE
# =============================================================================
# Extract all unique tickers to allow multi-selection by the user
tickers = df['ticker'].unique()
selected_tickers = st.multiselect(
    "Select tickers:",  # UI label
    tickers,           # Options
    default=tickers[:5] # Pre-select the first 5 tickers by default
)

# Date filters to allow users to select the time range for analysis
start_date = st.date_input("Start date", df['date'].min())
end_date = st.date_input("End date", df['date'].max())

# Apply filters to the DataFrame for subsequent charts and tables
filtered_df = df[
    (df['ticker'].isin(selected_tickers)) &
    (df['date'] >= pd.to_datetime(start_date)) &
    (df['date'] <= pd.to_datetime(end_date))
]

# If filters result in no data, show warning and stop
if filtered_df.empty:
    st.warning("No data for selected filters.")
    st.stop()

# =============================================================================
# PRICE OVER TIME CHART
# =============================================================================
# Line chart showing closing price trends over time for selected tickers
st.subheader("Price Over Time")
fig = px.line(
    filtered_df, 
    x='date', 
    y='close', 
    color='ticker',  # Color by ticker for comparison
    title="Closing Price Over Time"
)
st.plotly_chart(fig, use_container_width=True)

# =============================================================================
# TRADING VOLUME CHART
# =============================================================================
# Bar chart showing trading volume over time
st.subheader("Trading Volume")
fig_vol = px.bar(
    filtered_df, 
    x='date', 
    y='volume', 
    color='ticker', 
    title="Trading Volume Over Time"
)
st.plotly_chart(fig_vol, use_container_width=True)

# =============================================================================
# TOP MOVERS TABLE
# =============================================================================
# Aggregates the price_change column to compute total movement per ticker
# This helps identify which cryptocurrencies moved the most in the selected range
st.subheader("Top Movers (Price Change)")
top_movers = (
    filtered_df.groupby('ticker')['price_change']
    .sum()  # Sum of changes over the filtered period
    .sort_values(ascending=False)  # Sort descending to show largest movers first
)
st.table(top_movers)
