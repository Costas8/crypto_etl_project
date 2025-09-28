import os
import pandas as pd
import sqlite3
import logging
from kaggle.api.kaggle_api_extended import KaggleApi

# =============================================================================
# CONFIGURATION
# =============================================================================
DB_PATH = "market_data.db"  # SQLite database file
DATA_FOLDER = "data"        # Folder to store dataset CSV
CSV_FILE = os.path.join(DATA_FOLDER, "cryptocurrency.csv")  # Expected CSV
KAGGLE_DATASET = "adrianjuliusaluoch/hourly-crypto-stocks-market-data"

# Mapping CSV headers to standard database schema
COLUMN_MAP = {
    "timestamp": "date",
    "symbol": "ticker",
    "price_usd": "close",
    "vol_24h": "volume"
}

# =============================================================================
# LOGGING SETUP
# =============================================================================
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/etl.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# =============================================================================
# DEBUG PRINTS
# =============================================================================
print("ETL script started")
print("Current working directory:", os.getcwd())
print(f".kaggle folder exists? {os.path.exists('.kaggle')}")
print(f"Data folder exists? {os.path.exists(DATA_FOLDER)}")
print(f"CSV file exists? {os.path.exists(CSV_FILE)}")

# =============================================================================
# KAGGLE API SETUP
# =============================================================================
os.environ['KAGGLE_CONFIG_DIR'] = ".kaggle"

# =============================================================================
# STEP 1: EXTRACT
# =============================================================================
if not os.path.exists(DATA_FOLDER):
    os.makedirs(DATA_FOLDER)

try:
    if not os.path.exists(CSV_FILE):
        print("Downloading dataset from Kaggle...")
        logging.info("Downloading dataset from Kaggle...")
        api = KaggleApi()
        api.authenticate()
        api.dataset_download_files(KAGGLE_DATASET, path=DATA_FOLDER, unzip=True)
        print("Dataset downloaded and extracted successfully.")
        logging.info("Dataset downloaded and extracted successfully.")
    else:
        print("CSV already exists. Skipping download.")
        logging.info("CSV already exists. Skipping download.")
except Exception as e:
    print(f"Error downloading dataset: {e}")
    logging.error(f"Error downloading dataset: {e}")
    raise e

# =============================================================================
# STEP 2: TRANSFORM
# =============================================================================
def process_csv(file_path, column_map):
    """
    Reads cryptocurrency CSV, normalizes columns, converts data types,
    and calculates price changes between consecutive timestamps per ticker.
    """
    # Load CSV
    df = pd.read_csv(file_path)

    # Rename columns to standard schema
    df.rename(columns=column_map, inplace=True)

    # Ensure numeric columns are properly typed
    df['close'] = pd.to_numeric(df['close'], errors='coerce')

    # Parse 'volume' column which may contain symbols like $, B, M, K
    def parse_volume(x):
        if isinstance(x, str):
            x = x.replace('$', '').replace(',', '')
            x = x.replace('B', 'e9').replace('M', 'e6').replace('K', 'e3')
            try:
                return float(eval(x))
            except:
                return None
        return x

    df['volume'] = df['volume'].apply(parse_volume)

    # Convert 'date' to datetime
    df['date'] = pd.to_datetime(df['date'], errors='coerce')

    # Sort by ticker and date to compute time-based metrics
    df.sort_values(['ticker', 'date'], inplace=True)

    # Compute price change as difference from previous close per ticker
    df['price_change'] = df.groupby('ticker')['close'].diff()
    
    # Avoid FutureWarning by creating a copy before filling NaNs
    df = df.copy()
    df['price_change'] = df['price_change'].fillna(0)  # first row per ticker

    # Keep only relevant columns
    df = df[['date', 'ticker', 'close', 'volume', 'price_change']]

    # Drop rows with invalid values or duplicates
    df.dropna(inplace=True)
    df.drop_duplicates(inplace=True)

    return df

try:
    print("Processing cryptocurrency CSV...")
    logging.info("Processing cryptocurrency CSV...")
    df_crypto = process_csv(CSV_FILE, COLUMN_MAP)
    print(f"Cryptocurrency data processed: {df_crypto.shape[0]} rows.")
    logging.info(f"Cryptocurrency data processed: {df_crypto.shape[0]} rows.")
except Exception as e:
    print(f"Error processing CSV: {e}")
    logging.error(f"Error processing CSV: {e}")
    raise e

# =============================================================================
# STEP 3: LOAD INTO SQLITE
# =============================================================================
try:
    print(f"Loading data into SQLite database at {DB_PATH}...")
    logging.info(f"Loading data into SQLite database at {DB_PATH}...")
    conn = sqlite3.connect(DB_PATH)
    df_crypto.to_sql('crypto_data', conn, if_exists='replace', index=False)
    conn.close()
    print("Data loaded into SQLite successfully.")
    logging.info("Data loaded into SQLite successfully.")
except Exception as e:
    print(f"Error loading database: {e}")
    logging.error(f"Error loading database: {e}")
    raise e

print("ETL script finished")
logging.info("ETL pipeline completed successfully.")
