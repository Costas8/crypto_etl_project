import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

st.set_page_config(page_title="Crypto Dashboard", layout="wide")
st.title("Cryptocurrency Market Dashboard")

# -----------------------------
# LOAD DATA
# -----------------------------
conn = sqlite3.connect("market_data.db")
df = pd.read_sql("SELECT * FROM crypto_data", conn)
conn.close()

# Ensure date is datetime
df['date'] = pd.to_datetime(df['date'], errors='coerce')

if df.empty:
    st.warning("No data available. Run the ETL first.")
    st.stop()

# -----------------------------
# FILTERS
# -----------------------------
tickers = df['ticker'].unique()
selected_tickers = st.multiselect("Select tickers:", tickers, default=tickers[:5])

start_date = st.date_input("Start date", df['date'].min())
end_date = st.date_input("End date", df['date'].max())

filtered_df = df[
    (df['ticker'].isin(selected_tickers)) &
    (df['date'] >= pd.to_datetime(start_date)) &
    (df['date'] <= pd.to_datetime(end_date))
]

if filtered_df.empty:
    st.warning("No data for selected filters.")
    st.stop()

# -----------------------------
# PRICE CHART
# -----------------------------
st.subheader("Price Over Time")
fig = px.line(filtered_df, x='date', y='close', color='ticker', title="Closing Price Over Time")
st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# VOLUME CHART
# -----------------------------
st.subheader("Trading Volume")
fig_vol = px.bar(filtered_df, x='date', y='volume', color='ticker', title="Trading Volume Over Time")
st.plotly_chart(fig_vol, use_container_width=True)

# -----------------------------
# TOP MOVERS
# -----------------------------
st.subheader("Top Movers (Price Change)")
top_movers = filtered_df.groupby('ticker')['price_change'].sum().sort_values(ascending=False)
st.table(top_movers)
