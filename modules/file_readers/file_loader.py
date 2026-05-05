# File: modules/file_readers/file_loader.py
# Purpose: Automatically detect file type and use the correct reader

import os
from modules.file_readers.csv_reader   import load_csv_statement
from modules.file_readers.excel_reader import load_excel_statement
from modules.file_readers.pdf_reader   import load_pdf_statement
from modules.logger import setup_logger

logger = setup_logger("file_loader")

SUPPORTED_FORMATS = [".csv", ".xlsx", ".xls", ".pdf"]

def detect_file_type(file_path):

    filename  = os.path.basename(file_path)
    extension = os.path.splitext(file_path)[1].lower()

    logger.info(f"Detected file: '{filename}', Extension: '{extension}'")
    return extension


def load_statement(file_path):

    logger.info(f"=== Universal File Loader: {file_path} ===")

    if not os.path.exists(file_path):
        logger.error(f"File does not exist: {file_path}")
        return None

    file_size = os.path.getsize(file_path)
    logger.info(f"File size: {file_size} bytes")

    if file_size == 0:
        logger.error("File is empty (0 bytes).")
        return None

    extension = detect_file_type(file_path)

    if extension not in SUPPORTED_FORMATS:
        logger.error(f"Unsupported file format: '{extension}'. "
                     f"Supported: {SUPPORTED_FORMATS}")
        return None

    if extension == ".csv":
        logger.info("Using CSV reader...")
        return load_csv_statement(file_path)

    elif extension in [".xlsx", ".xls"]:
        logger.info("Using Excel reader...")
        dataframe = load_excel_statement(file_path)
        return dataframe

    elif extension == ".pdf":
        logger.info("Using PDF reader...")
        return load_pdf_statement(file_path)

    else:
        logger.error(f"No reader available for: {extension}")
        return None