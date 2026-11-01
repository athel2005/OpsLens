from logger import logger

# Data cleaning code
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "Online Retail.xlsx"

PROCESSED_DATA_PATH = BASE_DIR / "data" / "processed" / "cleaned_online_retail.csv"


EXPECTED_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country"
]


def load_data():
    df = pd.read_excel(RAW_DATA_PATH)

    return df


def validate_columns(df):
    missing_columns = set(EXPECTED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

def remove_duplicates(df):
    initial_rows = len(df)

    df = df.drop_duplicates()

    removed_rows = initial_rows - len(df)

    logger.info(f"Removed {removed_rows} duplicate rows.")

    return df


def remove_cancellations(df):
    initial_rows = len(df)

    df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]

    removed_rows = initial_rows - len(df)

    logger.info(f"Removed {removed_rows} cancellation rows.")

    return df


def remove_invalid_quantities(df):
    initial_rows = len(df)

    df = df[df["Quantity"] > 0]

    removed_rows = initial_rows - len(df)

    logger.info(f"Removed {removed_rows} rows with invalid quantities.")

    return df


def remove_invalid_prices(df):
    initial_rows = len(df)

    df = df[df["UnitPrice"] >= 0]

    removed_rows = initial_rows - len(df)

    logger.info(f"Removed {removed_rows} rows with negative prices.")

    return df


def create_revenue(df):
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]

    logger.info("Revenue column created.")

    return df

def save_data(df):
    df.to_csv(PROCESSED_DATA_PATH, index=False)

    logger.info(
        f"Cleaned dataset saved to {PROCESSED_DATA_PATH}"
    )

if __name__ == "__main__":
    logger.info("Starting data cleaning process.")

    df = load_data()

    validate_columns(df)

    print(f"Original dataset: {df.shape}")

    df = remove_duplicates(df)
    df = remove_cancellations(df)
    df = remove_invalid_quantities(df)
    df = remove_invalid_prices(df)
    df = create_revenue(df)

    print(f"Cleaned dataset: {df.shape}")

    save_data(df)

    logger.info("Data cleaning process completed successfully.")
