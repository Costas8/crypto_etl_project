# Cryptocurrency ETL & Dashboard Project

## Overview
This project is a **fully automated cryptocurrency ETL pipeline** with a **Streamlit dashboard** for interactive data visualization. It fetches hourly crypto market data from Kaggle, processes it, stores it in a SQLite database, and visualizes key metrics like prices, trading volumes, and top movers.

---

## Features
- **Automated ETL Pipeline**:
  - Downloads the dataset from Kaggle.
  - Cleans and transforms the data.
  - Calculates price changes per cryptocurrency.
  - Loads data into a local SQLite database.

- **Streamlit Dashboard**:
  - Filter by cryptocurrency tickers and date ranges.
  - Interactive line chart for closing prices.
  - Bar chart for trading volumes.
  - Top movers table based on price changes.

- **Robust Logging**:
  - ETL pipeline logs every step in `logs/etl.log`.
  - Errors are captured and reported.

- **Configurable and Reusable**:
  - Kaggle API key stored securely in `.kaggle/`.
  - `.gitignore` ensures sensitive files are not committed.

---

## Project Structure

crypto_etl_project/
│
├── app.py # Streamlit dashboard
├── etl_pipeline.py # ETL script
├── market_data.db # SQLite database (generated)
├── requirements.txt # Python dependencies
├── data/ # CSV dataset (downloaded by ETL)
├── logs/ # ETL logs
├── tests/ # Optional test scripts
└── .gitignore # Git ignore file


---

## Setup & Running Locally

> The following steps will get the project up and running on your local machine.

### 1. Clone the repository
```bash
# Clone the project repository from GitHub
git clone https://github.com/YourUsername/crypto_etl_project.git
cd crypto_etl_project

# Create a Python virtual environment to isolate dependencies
python -m venv venv

# Activate the virtual environment (Windows)
source venv/Scripts/activate

# Activate the virtual environment (Linux/macOS)
# source venv/bin/activate

# Install required Python packages
pip install --upgrade pip
pip install -r requirements.txt

#Go to Kaggle account settings and create an API token
##Place kaggle.json into .kaggle/
#Dataset Name: Hourly Crypto and Stocks Market Data 
#URL - https://www.kaggle.com/adrianjuliusaluoch/hourly-crypto-stocks-market-data 

# Execute the ETL script to download, process, and store cryptocurrency data
python etl_pipeline.py

# Launch the interactive dashboard
streamlit run app.py
