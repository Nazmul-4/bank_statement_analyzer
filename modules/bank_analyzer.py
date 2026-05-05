# File: modules/bank_analyzer.py

import config
from modules.logger import setup_logger

logger = setup_logger("bank_analyzer")


def calculate_total_income(transactions):
    total = 0
    for transaction in transactions:
        if transaction.get("type") == "credit":
            total += transaction.get("amount", 0)
    return round(total, 2)


def calculate_total_expense(transactions):
    total = 0
    for transaction in transactions:
        if transaction.get("type") == "debit":
            total += transaction.get("amount", 0)
    return round(total, 2)


def calculate_balance(income, expense):
    return round(income - expense, 2)


def get_largest_expense(transactions):
    debits = [
        t for t in transactions
        if t.get("type") == "debit"
    ]
    if not debits:
        return None
    return max(debits, key=lambda t: t.get("amount", 0))


def get_largest_income(transactions):
    credits = [
        t for t in transactions
        if t.get("type") == "credit"
    ]
    if not credits:
        return None
    return max(credits, key=lambda t: t.get("amount", 0))


def calculate_average_transaction(transactions):
    if not transactions:
        return 0
    total = sum(t.get("amount", 0) for t in transactions)
    return round(total / len(transactions), 2)


def generate_summary(transactions):

    logger.info("Generating financial summary...")

    try:
        income  = calculate_total_income(transactions)
        expense = calculate_total_expense(transactions)
        balance = calculate_balance(income, expense)

        largest_expense = get_largest_expense(transactions)
        largest_income  = get_largest_income(transactions)
        average         = calculate_average_transaction(transactions)

        savings_rate = round(
            (balance / income * 100) if income > 0 else 0, 1
        )

        summary = {
            "status":          "success",
            "project":         config.PROJECT_NAME,
            "currency":        config.DEFAULT_CURRENCY,
            "total_income":    income,
            "total_expense":   expense,
            "balance":         balance,
            "savings_rate":    savings_rate,
            "total_count":     len(transactions),
            "average_amount":  average,
            "largest_expense": largest_expense,
            "largest_income":  largest_income,
        }

        logger.info(
            f"Summary complete — "
            f"Income: {income:,.2f}, "
            f"Expense: {expense:,.2f}, "
            f"Balance: {balance:,.2f}, "
            f"Savings: {savings_rate}%"
        )

        return summary

    except Exception as error:
        logger.error(f"Error generating summary: {error}")
        return {"status": "error", "message": str(error)}