# File: modules/file_readers/csv_reader.py
# Purpose: Read and clean CSV bank statement files

import pandas
from modules.logger import setup_logger

logger = setup_logger("csv_reader")

def read_csv_file(file_path):

    logger.info(f"Attempting to read CSV file: {file_path}")

    try:
        dataframe = pandas.read_csv(file_path)

        logger.info(f"Successfully read CSV. Rows found: {len(dataframe)}")
        logger.debug(f"Columns found: {list(dataframe.columns)}")

        return dataframe

    except FileNotFoundError:
        logger.error(f"CSV file not found at path: {file_path}")
        return None

    except pandas.errors.EmptyDataError:
        logger.error(f"CSV file is empty: {file_path}")
        return None

    except Exception as error:
        logger.critical(f"Unexpected error reading CSV: {error}")
        return None


def validate_csv_columns(dataframe):

    logger.info("Validating CSV columns...")

    required_columns = ["date", "type", "amount", "description"]

    actual_columns = list(dataframe.columns)

    missing_columns = []
    for column in required_columns:
        if column not in actual_columns:
            missing_columns.append(column)

    if len(missing_columns) > 0:
        logger.error(f"Missing required columns: {missing_columns}")
        return False, missing_columns

    logger.info("All required columns present.")
    return True, []


def clean_csv_data(dataframe):

    logger.info("Cleaning CSV data...")

    original_count = len(dataframe)

    dataframe = dataframe.dropna(subset=["amount", "type"])

    dataframe = dataframe[
        dataframe["type"].isin(["credit", "debit"])
    ]

    dataframe["amount"] = pandas.to_numeric(
        dataframe["amount"],
        errors="coerce"
    )

    dataframe = dataframe.dropna(subset=["amount"])

    dataframe = dataframe[dataframe["amount"] > 0]

    dataframe["description"] = dataframe["description"].fillna("No description")

    dataframe["description"] = dataframe["description"].str.strip()

    cleaned_count = len(dataframe)
    removed_count = original_count - cleaned_count

    logger.info(f"Cleaning complete. Original: {original_count} rows. "
                f"Cleaned: {cleaned_count} rows. Removed: {removed_count} rows.")

    return dataframe


def convert_to_transactions(dataframe):

    logger.info("Converting dataframe to transaction list...")

    transactions = []

    for index, row in dataframe.iterrows():

        transaction = {
            "date":        str(row["date"]),
            "type":        str(row["type"]).lower().strip(),
            "amount":      float(row["amount"]),
            "description": str(row["description"])
        }

        transactions.append(transaction)

    logger.info(f"Converted {len(transactions)} rows to transaction dictionaries.")

    return transactions


def load_csv_statement(file_path):

    logger.info(f"=== Loading CSV Statement: {file_path} ===")

    dataframe = read_csv_file(file_path)
    if dataframe is None:
        return None

    is_valid, missing = validate_csv_columns(dataframe)
    if not is_valid:
        return None

    dataframe = clean_csv_data(dataframe)

    transactions = convert_to_transactions(dataframe)

    logger.info(f"=== CSV Statement loaded successfully. "
                f"{len(transactions)} transactions ready. ===")

    return transactions