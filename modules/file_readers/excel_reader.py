# File: modules/file_readers/excel_reader.py
# Purpose: Read Excel bank statement files (.xlsx)

import pandas
from modules.logger import setup_logger

logger = setup_logger("excel_reader")

def read_excel_file(file_path, sheet_name=0):

    logger.info(f"Reading Excel file: {file_path}, Sheet: {sheet_name}")

    try:
        dataframe = pandas.read_excel(
            file_path,
            sheet_name=sheet_name,
            engine="openpyxl"
        )

        logger.info(f"Excel read successful. Rows: {len(dataframe)}, "
                    f"Columns: {list(dataframe.columns)}")

        return dataframe

    except FileNotFoundError:
        logger.error(f"Excel file not found: {file_path}")
        return None

    except Exception as error:
        logger.error(f"Error reading Excel file: {error}")
        return None


def get_all_sheet_names(file_path):

    logger.info(f"Getting sheet names from: {file_path}")

    try:
        excel_file = pandas.ExcelFile(file_path, engine="openpyxl")
        sheet_names = excel_file.sheet_names
        logger.info(f"Sheets found: {sheet_names}")
        return sheet_names

    except Exception as error:
        logger.error(f"Error getting sheet names: {error}")
        return []


def load_excel_statement(file_path, sheet_name=0):

    logger.info(f"=== Loading Excel Statement: {file_path} ===")

    sheet_names = get_all_sheet_names(file_path)
    if len(sheet_names) > 1:
        logger.info(f"Multiple sheets found: {sheet_names}. "
                    f"Using sheet: {sheet_name}")

    dataframe = read_excel_file(file_path, sheet_name)
    if dataframe is None:
        return None

    dataframe.columns = [
        str(col).lower().strip().replace(" ", "_")
        for col in dataframe.columns
    ]

    logger.info(f"Normalized column names: {list(dataframe.columns)}")

    return dataframe