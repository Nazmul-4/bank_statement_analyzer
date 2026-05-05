# File: modules/validator.py
# Purpose: Validate and transform all incoming data
#          before it enters the system

import re
from datetime import datetime
from modules.logger import setup_logger

logger = setup_logger("validator")

VALID_TRANSACTION_TYPES = ["credit", "debit"]
MIN_AMOUNT              = 0.01
MAX_AMOUNT              = 10_000_000
VALID_DATE_FORMATS      = [
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%m/%d/%Y",
    "%d-%m-%Y",
    "%Y/%m/%d",
]

# ─────────────────────────────────────────
# SECTION 1: Individual Field Validators
# ─────────────────────────────────────────

def validate_amount(amount):

    logger.debug(f"Validating amount: {amount}")

    errors = []

    if amount is None:
        errors.append("Amount is missing (None).")
        return False, errors

    try:
        amount = float(amount)
    except (ValueError, TypeError):
        errors.append(
            f"Amount '{amount}' cannot be converted to a number."
        )
        return False, errors

    if amount < MIN_AMOUNT:
        errors.append(
            f"Amount {amount} is too small. Minimum is {MIN_AMOUNT}."
        )

    if amount > MAX_AMOUNT:
        errors.append(
            f"Amount {amount} is too large. Maximum is {MAX_AMOUNT}."
        )

    if errors:
        logger.warning(f"Amount validation failed: {errors}")
        return False, errors

    logger.debug(f"Amount {amount} is valid.")
    return True, []


def validate_transaction_type(transaction_type):

    logger.debug(f"Validating type: {transaction_type}")

    errors = []

    if transaction_type is None:
        errors.append("Transaction type is missing.")
        return False, errors

    normalized_type = str(transaction_type).lower().strip()

    if normalized_type not in VALID_TRANSACTION_TYPES:
        errors.append(
            f"Invalid type '{transaction_type}'. "
            f"Must be one of: {VALID_TRANSACTION_TYPES}."
        )
        return False, errors

    logger.debug(f"Type '{normalized_type}' is valid.")
    return True, []


def validate_date(date_string):

    logger.debug(f"Validating date: {date_string}")

    errors = []

    if date_string is None or str(date_string).strip() == "":
        errors.append("Date is missing or empty.")
        return False, errors, None

    date_string = str(date_string).strip()

    parsed_date = None

    for date_format in VALID_DATE_FORMATS:
        try:
            parsed_date = datetime.strptime(date_string, date_format)
            logger.debug(
                f"Date '{date_string}' matched format '{date_format}'."
            )
            break
        except ValueError:
            continue

    if parsed_date is None:
        errors.append(
            f"Date '{date_string}' does not match any known format. "
            f"Accepted formats: {VALID_DATE_FORMATS}."
        )
        return False, errors, None

    current_date = datetime.now()
    if parsed_date > current_date:
        errors.append(
            f"Date '{date_string}' is in the future. "
            f"Future-dated transactions are not allowed."
        )
        return False, errors, None

    earliest_date = datetime(2000, 1, 1)
    if parsed_date < earliest_date:
        errors.append(
            f"Date '{date_string}' is too old. "
            f"Transactions before year 2000 are not accepted."
        )
        return False, errors, None

    return True, [], parsed_date


def validate_description(description):

    logger.debug(f"Validating description: {description}")

    if description is None or str(description).strip() == "":
        logger.debug("Description empty — using default.")
        return True, [], "No description provided"

    description = str(description).strip()

    if len(description) > 500:
        logger.warning(f"Description too long ({len(description)} chars). Truncating.")
        description = description[:500]

    cleaned = re.sub(r"[<>{}|\[\]\\]", "", description)

    if cleaned != description:
        logger.warning(
            f"Removed special characters from description: "
            f"'{description}' → '{cleaned}'"
        )

    return True, [], cleaned


# ─────────────────────────────────────────
# SECTION 2: Full Transaction Validator
# ─────────────────────────────────────────

def validate_transaction(transaction, index=0):

    logger.debug(f"Validating transaction at index {index}: {transaction}")

    all_errors  = []
    is_valid    = True
    clean_data  = {}

    if not isinstance(transaction, dict):
        return False, [f"Transaction {index} is not a dictionary."], {}

    amount_valid, amount_errors = validate_amount(
        transaction.get("amount")
    )
    if not amount_valid:
        is_valid = False
        all_errors.extend(
            [f"[amount] {e}" for e in amount_errors]
        )
    else:
        clean_data["amount"] = float(transaction["amount"])

    type_valid, type_errors = validate_transaction_type(
        transaction.get("type")
    )
    if not type_valid:
        is_valid = False
        all_errors.extend(
            [f"[type] {e}" for e in type_errors]
        )
    else:
        clean_data["type"] = str(transaction["type"]).lower().strip()

    date_valid, date_errors, parsed_date = validate_date(
        transaction.get("date")
    )
    if not date_valid:
        logger.warning(f"Transaction {index} has invalid date. "
                       f"Will use today's date as fallback.")
        clean_data["date"] = datetime.now().strftime("%Y-%m-%d")
    else:
        clean_data["date"] = parsed_date.strftime("%Y-%m-%d")

    desc_valid, desc_errors, clean_desc = validate_description(
        transaction.get("description")
    )
    clean_data["description"] = clean_desc

    if is_valid:
        logger.debug(f"Transaction {index} passed validation.")
    else:
        logger.warning(
            f"Transaction {index} failed validation. "
            f"Errors: {all_errors}"
        )

    return is_valid, all_errors, clean_data

# ─────────────────────────────────────────
# SECTION 3: Batch Validator
# ─────────────────────────────────────────

def validate_transactions_batch(transactions):

    logger.info(f"Starting batch validation for {len(transactions)} transactions...")

    valid_transactions   = []
    invalid_transactions = []
    validation_report    = {
        "total_received": len(transactions),
        "total_valid":    0,
        "total_invalid":  0,
        "error_summary":  []
    }

    for index, transaction in enumerate(transactions):

        is_valid, errors, clean_data = validate_transaction(
            transaction, index
        )

        if is_valid:
            valid_transactions.append(clean_data)

        else:
            invalid_transactions.append({
                "index":               index,
                "original_data":       transaction,
                "validation_errors":   errors
            })

            validation_report["error_summary"].append({
                "row":    index,
                "errors": errors
            })

    validation_report["total_valid"]   = len(valid_transactions)
    validation_report["total_invalid"] = len(invalid_transactions)

    acceptance_rate = (
        len(valid_transactions) / len(transactions) * 100
        if len(transactions) > 0 else 0
    )

    logger.info(
        f"Batch validation complete. "
        f"Valid: {len(valid_transactions)}, "
        f"Invalid: {len(invalid_transactions)}, "
        f"Acceptance rate: {acceptance_rate:.1f}%"
    )

    if acceptance_rate < 50:
        logger.warning(
            f"Less than 50% of transactions are valid ({acceptance_rate:.1f}%). "
            f"This data may have serious quality issues."
        )

    return valid_transactions, invalid_transactions, validation_report