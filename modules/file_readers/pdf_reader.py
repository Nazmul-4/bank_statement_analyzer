# File: modules/file_readers/pdf_reader.py
# Purpose: Extract transaction data from PDF bank statements

import pdfplumber
import re
from modules.logger import setup_logger

logger = setup_logger("pdf_reader")

def read_pdf_pages(file_path):

    logger.info(f"Opening PDF file: {file_path}")

    try:
        all_text = []

        with pdfplumber.open(file_path) as pdf:

            total_pages = len(pdf.pages)
            logger.info(f"PDF has {total_pages} pages.")

            for page_number, page in enumerate(pdf.pages):

                page_text = page.extract_text()

                if page_text:
                    all_text.append({
                        "page":    page_number + 1,
                        "content": page_text
                    })
                    logger.debug(f"Extracted text from page {page_number + 1}.")
                else:
                    logger.warning(f"Page {page_number + 1} has no extractable text. "
                                   f"May be a scanned image.")

        logger.info(f"PDF reading complete. {len(all_text)} pages with text.")
        return all_text

    except FileNotFoundError:
        logger.error(f"PDF not found: {file_path}")
        return []

    except Exception as error:
        logger.error(f"Error reading PDF: {error}")
        return []


def extract_tables_from_pdf(file_path):

    logger.info(f"Extracting tables from PDF: {file_path}")

    all_tables = []

    try:
        with pdfplumber.open(file_path) as pdf:

            for page_number, page in enumerate(pdf.pages):

                tables = page.extract_tables()

                if tables:
                    for table in tables:
                        all_tables.append({
                            "page":  page_number + 1,
                            "table": table
                        })
                    logger.debug(f"Found {len(tables)} table(s) on page {page_number + 1}.")

        logger.info(f"Table extraction complete. {len(all_tables)} tables found.")
        return all_tables

    except Exception as error:
        logger.error(f"Error extracting tables: {error}")
        return []


def parse_transactions_from_table(table_data):

    logger.info("Parsing transactions from extracted table...")

    transactions = []

    if len(table_data) == 0:
        logger.warning("No table data to parse.")
        return transactions

    header_row = table_data[0]
    data_rows   = table_data[1:]

    logger.debug(f"Header row: {header_row}")
    logger.debug(f"Data rows count: {len(data_rows)}")

    for row_index, row in enumerate(data_rows):

        if row is None or len(row) < 4:
            logger.warning(f"Skipping invalid row at index {row_index}: {row}")
            continue

        try:
            date        = str(row[0]).strip() if row[0] else ""
            description = str(row[1]).strip() if row[1] else "No description"
            debit_str   = str(row[2]).strip() if row[2] else ""
            credit_str  = str(row[3]).strip() if row[3] else ""

            debit_str  = re.sub(r"[^\d.]", "", debit_str)
            credit_str = re.sub(r"[^\d.]", "", credit_str)

            if credit_str and float(credit_str) > 0:
                transaction = {
                    "date":        date,
                    "type":        "credit",
                    "amount":      float(credit_str),
                    "description": description
                }
                transactions.append(transaction)

            elif debit_str and float(debit_str) > 0:
                transaction = {
                    "date":        date,
                    "type":        "debit",
                    "amount":      float(debit_str),
                    "description": description
                }
                transactions.append(transaction)

        except Exception as error:
            logger.warning(f"Could not parse row {row_index}: {row}. Error: {error}")
            continue

    logger.info(f"Parsed {len(transactions)} valid transactions from table.")
    return transactions


def load_pdf_statement(file_path):

    logger.info(f"=== Loading PDF Statement: {file_path} ===")

    tables = extract_tables_from_pdf(file_path)

    if len(tables) == 0:
        logger.warning("No tables found in PDF. Trying text extraction...")
        pages = read_pdf_pages(file_path)
        logger.info(f"Extracted {len(pages)} pages of raw text. "
                    f"Manual parsing required for this PDF format.")
        return []

    all_transactions = []

    for table_info in tables:
        table_data   = table_info["table"]
        transactions = parse_transactions_from_table(table_data)
        all_transactions.extend(transactions)

    logger.info(f"=== PDF loaded. Total transactions: {len(all_transactions)} ===")
    return all_transactions