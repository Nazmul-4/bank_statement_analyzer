# File: modules/file_readers/__init__.py
# Purpose: Initialize the file_readers sub-package

# Use '..' to go up one level to the 'modules' folder
from ..bank_analyzer import calculate_total_income
from ..bank_analyzer import calculate_total_expense
from ..bank_analyzer import generate_summary
from ..score_calculator import calculate_credit_score

print("File readers sub-package loaded successfully.")