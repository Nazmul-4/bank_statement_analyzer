# File: modules/transformer.py
# Purpose: Transform raw validated data into
#          enriched, analysis-ready format

from datetime import datetime
from modules.logger import setup_logger

logger = setup_logger("transformer")

CATEGORY_KEYWORDS = {
    "salary":      ["salary", "wages", "payroll", "pay"],
    "rent":        ["rent", "lease", "housing"],
    "food":        ["grocery", "groceries", "restaurant",
                    "food", "dining", "cafe", "coffee"],
    "utilities":   ["electricity", "water", "gas",
                    "internet", "phone", "bill"],
    "transport":   ["uber", "taxi", "bus", "train",
                    "fuel", "transport", "travel"],
    "healthcare":  ["hospital", "doctor", "pharmacy",
                    "medicine", "clinic", "medical"],
    "education":   ["school", "university", "tuition",
                    "course", "training"],
    "freelance":   ["freelance", "consulting", "contract",
                    "project", "bonus"],
    "other":       []
}


def categorize_transaction(description):

    if not description:
        return "other"

    description_lower = description.lower()

    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in description_lower:
                logger.debug(
                    f"Matched '{description}' → category '{category}' "
                    f"via keyword '{keyword}'"
                )
                return category

    return "other"


def add_month_year(date_string):

    try:
        date_object = datetime.strptime(date_string, "%Y-%m-%d")
        month_year  = date_object.strftime("%Y-%m")
        return month_year
    except Exception:
        return "unknown"


def enrich_transaction(transaction):

    enriched = transaction.copy()

    enriched["category"] = categorize_transaction(
        transaction.get("description", "")
    )

    enriched["month"] = add_month_year(
        transaction.get("date", "")
    )

    amount = transaction.get("amount", 0)
    if amount >= 100_000:
        enriched["size"] = "large"
    elif amount >= 10_000:
        enriched["size"] = "medium"
    else:
        enriched["size"] = "small"

    enriched["is_large_transaction"] = amount >= 100_000

    return enriched


def enrich_all_transactions(transactions):

    logger.info(f"Enriching {len(transactions)} transactions...")

    enriched_list = []

    for transaction in transactions:
        enriched = enrich_transaction(transaction)
        enriched_list.append(enriched)

    categories_found = set(
        t["category"] for t in enriched_list
    )
    logger.info(f"Categories found: {categories_found}")

    large_count = sum(
        1 for t in enriched_list if t["is_large_transaction"]
    )
    logger.info(f"Large transactions (≥100,000): {large_count}")

    return enriched_list


def group_by_category(transactions):

    logger.info("Grouping transactions by category...")

    groups = {}

    for transaction in transactions:
        category = transaction["category"]

        if category not in groups:
            groups[category] = {
                "category":     category,
                "count":        0,
                "total_amount": 0,
                "transactions": []
            }

        groups[category]["count"]        += 1
        groups[category]["total_amount"] += transaction["amount"]
        groups[category]["transactions"].append(transaction)

    for category in groups:
        avg = groups[category]["total_amount"] / groups[category]["count"]
        groups[category]["average_amount"] = round(avg, 2)

    logger.info(f"Grouped into {len(groups)} categories: "
                f"{list(groups.keys())}")

    return groups


def group_by_month(transactions):

    logger.info("Grouping transactions by month...")

    monthly = {}

    for transaction in transactions:
        month = transaction.get("month", "unknown")

        if month not in monthly:
            monthly[month] = {
                "month":   month,
                "income":  0,
                "expense": 0,
                "count":   0
            }

        if transaction["type"] == "credit":
            monthly[month]["income"] += transaction["amount"]
        else:
            monthly[month]["expense"] += transaction["amount"]

        monthly[month]["count"] += 1

    for month in monthly:
        monthly[month]["balance"] = (
            monthly[month]["income"] - monthly[month]["expense"]
        )
        monthly[month]["savings_rate"] = round(
            (monthly[month]["balance"] / monthly[month]["income"] * 100)
            if monthly[month]["income"] > 0 else 0,
            1
        )

    sorted_monthly = dict(sorted(monthly.items()))

    return sorted_monthly