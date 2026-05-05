# File: config.py
# Central configuration for the entire system

PROJECT_NAME    = "Universal Statement Analyzer"
VERSION         = "1.0.0"
AUTHOR          = "Your Company Name"

DEFAULT_CURRENCY = "BDT"

MIN_AMOUNT       = 0.01
MAX_AMOUNT       = 10_000_000

SUPPORTED_FILE_FORMATS = [".csv", ".xlsx", ".xls", ".pdf"]

VALID_TRANSACTION_TYPES = ["credit", "debit"]

VALID_DATE_FORMATS = [
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%m/%d/%Y",
    "%d-%m-%Y",
    "%Y/%m/%d",
]

CREDIT_SCORE_MIN = 300
CREDIT_SCORE_MAX = 850

REPORTS_FOLDER = "reports"
LOGS_FOLDER    = "logs"
DATA_FOLDER    = "data"

CATEGORY_KEYWORDS = {
    "salary":     ["salary", "wages", "payroll", "pay"],
    "rent":       ["rent", "lease", "housing"],
    "food":       ["grocery", "groceries", "restaurant",
                   "food", "dining", "cafe"],
    "utilities":  ["electricity", "water", "gas",
                   "internet", "phone", "bill"],
    "transport":  ["uber", "taxi", "bus", "fuel",
                   "transport", "travel"],
    "healthcare": ["hospital", "doctor", "pharmacy",
                   "medicine", "clinic"],
    "education":  ["school", "university", "tuition",
                   "course", "training"],
    "freelance":  ["freelance", "consulting", "bonus",
                   "contract", "project"],
    "other":      []
}