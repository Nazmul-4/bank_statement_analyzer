# File: main.py
# The entry point — run this file to start everything

import os
import sys
from modules.pipeline import run_full_analysis

DEMO_DATA_CSV = """date,type,amount,description
2024-01-01,credit,65000,Monthly Salary
2024-01-03,debit,18000,House Rent
2024-01-05,credit,12000,Freelance Project
2024-01-07,debit,5500,Grocery Shopping
2024-01-10,debit,2200,Electricity Bill
2024-01-12,debit,1800,Internet Bill
2024-01-14,credit,8000,Consulting Bonus
2024-01-16,debit,3200,Restaurant Dining
2024-01-18,debit,2500,Transport Fuel
2024-01-20,debit,4000,Medical Checkup
2024-01-22,credit,5000,Part-time Teaching
2024-01-25,debit,1500,Phone Bill
2024-01-27,debit,6000,University Tuition
2024-01-28,credit,3000,Freelance Design
2024-02-01,credit,65000,Monthly Salary
2024-02-03,debit,18000,House Rent
2024-02-05,debit,4800,Grocery Shopping
2024-02-08,credit,15000,Project Payment
2024-02-12,debit,2200,Electricity Bill
2024-02-15,debit,8000,Hospital Bill
2024-02-20,debit,3500,Restaurant Dining
2024-02-22,debit,2000,Transport Fuel
2024-02-25,debit,1500,Phone Bill
2024-02-27,credit,4000,Bonus Payment
"""


def create_demo_file():

    os.makedirs("data", exist_ok=True)

    demo_path = "data/demo_statement.csv"

    with open(demo_path, "w", encoding="utf-8") as f:
        f.write(DEMO_DATA_CSV)

    print(f"  Demo file created: {demo_path}")
    return demo_path


def print_result(result):

    if not result.get("pipeline_status", {}).get("success"):
        print("\n  PIPELINE FAILED")
        print(f"  Error: {result['pipeline_status'].get('error')}")
        print(f"  Completed steps: {result['pipeline_status']['completed']}")
        return

    if "report_text" in result:
        print(result["report_text"])
    else:
        summary = result.get("summary", {})
        print(f"\n  Income : {summary.get('total_income', 0):>12,.2f}")
        print(f"  Expense: {summary.get('total_expense', 0):>12,.2f}")
        print(f"  Balance: {summary.get('balance', 0):>12,.2f}")
        print(f"  Score  : {result['credit']['score']} "
              f"({result['credit']['grade']})")

    print(f"\n  Report saved to: {result.get('report_path', 'N/A')}")


def main():

    print("\n" + "=" * 60)
    print(f"  Universal Statement Analyzer — v1.0.0")
    print("=" * 60)

    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        print(f"\n  Analyzing file: {file_path}")

    else:
        print("\n  No file provided. Creating demo data...")
        file_path = create_demo_file()

    print(f"\n  Running analysis on: {file_path}")
    print("  Please wait...\n")

    result = run_full_analysis(file_path)

    print_result(result)


if __name__ == "__main__":
    main()