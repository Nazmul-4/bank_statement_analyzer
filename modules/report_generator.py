# File: modules/report_generator.py
# Purpose: Generate a professional text report
#          from the full analysis result

import os
from datetime import datetime
import config
from modules.logger import setup_logger

logger = setup_logger("report_generator")

SEPARATOR_HEAVY = "=" * 60
SEPARATOR_LIGHT = "-" * 60


def build_report(analysis_result):

    logger.info("Building report...")

    lines = []

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines.append(SEPARATOR_HEAVY)
    lines.append(f"  {config.PROJECT_NAME}")
    lines.append(f"  Version : {config.VERSION}")
    lines.append(f"  Report  : {now}")
    lines.append(SEPARATOR_HEAVY)

    summary = analysis_result.get("summary", {})

    lines.append("")
    lines.append("  FINANCIAL SUMMARY")
    lines.append(SEPARATOR_LIGHT)
    lines.append(
        f"  {'Currency':<20}: {summary.get('currency', 'N/A')}"
    )
    lines.append(
        f"  {'Total Income':<20}: "
        f"{summary.get('total_income', 0):>15,.2f}"
    )
    lines.append(
        f"  {'Total Expense':<20}: "
        f"{summary.get('total_expense', 0):>15,.2f}"
    )
    lines.append(
        f"  {'Balance':<20}: "
        f"{summary.get('balance', 0):>15,.2f}"
    )
    lines.append(
        f"  {'Savings Rate':<20}: "
        f"{summary.get('savings_rate', 0):>14.1f}%"
    )
    lines.append(
        f"  {'Transactions':<20}: "
        f"{summary.get('total_count', 0):>15}"
    )
    lines.append(
        f"  {'Avg Transaction':<20}: "
        f"{summary.get('average_amount', 0):>15,.2f}"
    )

    largest_expense = summary.get("largest_expense")
    if largest_expense:
        lines.append("")
        lines.append(
            f"  {'Largest Expense':<20}: "
            f"{largest_expense.get('description', 'N/A'):<20} "
            f"{largest_expense.get('amount', 0):>10,.2f}"
        )

    largest_income = summary.get("largest_income")
    if largest_income:
        lines.append(
            f"  {'Largest Income':<20}: "
            f"{largest_income.get('description', 'N/A'):<20} "
            f"{largest_income.get('amount', 0):>10,.2f}"
        )

    credit = analysis_result.get("credit", {})
    lines.append("")
    lines.append("  CREDIT ASSESSMENT")
    lines.append(SEPARATOR_LIGHT)
    lines.append(f"  {'Score':<20}: {credit.get('score', 'N/A'):>15}")
    lines.append(f"  {'Grade':<20}: {credit.get('grade', 'N/A'):>15}")
    lines.append(f"  {'Risk Level':<20}: {credit.get('risk_level', 'N/A'):>15}")
    lines.append(f"  {'Assessment':<20}: {credit.get('description', 'N/A')}")

    by_category = analysis_result.get("by_category", {})
    if by_category:
        lines.append("")
        lines.append("  SPENDING BY CATEGORY")
        lines.append(SEPARATOR_LIGHT)
        lines.append(
            f"  {'Category':<15} {'Count':>6} "
            f"{'Total':>15} {'Average':>12}"
        )
        lines.append(f"  {'-'*15} {'-'*6} {'-'*15} {'-'*12}")

        sorted_categories = sorted(
            by_category.items(),
            key=lambda item: item[1]["total_amount"],
            reverse=True
        )

        for category, data in sorted_categories:
            lines.append(
                f"  {category:<15} "
                f"{data['count']:>6} "
                f"{data['total_amount']:>15,.2f} "
                f"{data['average_amount']:>12,.2f}"
            )

    by_month = analysis_result.get("by_month", {})
    if by_month:
        lines.append("")
        lines.append("  MONTHLY BREAKDOWN")
        lines.append(SEPARATOR_LIGHT)
        lines.append(
            f"  {'Month':<12} {'Income':>12} "
            f"{'Expense':>12} {'Balance':>12} {'Savings':>8}"
        )
        lines.append(
            f"  {'-'*12} {'-'*12} {'-'*12} {'-'*12} {'-'*8}"
        )

        for month, data in by_month.items():
            lines.append(
                f"  {month:<12} "
                f"{data['income']:>12,.2f} "
                f"{data['expense']:>12,.2f} "
                f"{data['balance']:>12,.2f} "
                f"{data['savings_rate']:>7.1f}%"
            )

    validation = analysis_result.get("validation_report", {})
    lines.append("")
    lines.append("  DATA QUALITY REPORT")
    lines.append(SEPARATOR_LIGHT)
    lines.append(
        f"  {'Received':<20}: {validation.get('total_received', 0):>10}"
    )
    lines.append(
        f"  {'Valid':<20}: {validation.get('total_valid', 0):>10}"
    )
    lines.append(
        f"  {'Invalid':<20}: {validation.get('total_invalid', 0):>10}"
    )

    total    = validation.get("total_received", 0)
    valid    = validation.get("total_valid", 0)
    quality  = round((valid / total * 100) if total > 0 else 0, 1)
    lines.append(f"  {'Data Quality':<20}: {quality:>9.1f}%")

    lines.append("")
    lines.append(SEPARATOR_HEAVY)
    lines.append(f"  END OF REPORT — {config.PROJECT_NAME}")
    lines.append(SEPARATOR_HEAVY)

    return "\n".join(lines)


def save_report(report_text, file_path=None):

    if not os.path.exists(config.REPORTS_FOLDER):
        os.makedirs(config.REPORTS_FOLDER)

    if file_path is None:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        file_path = f"{config.REPORTS_FOLDER}/report_{timestamp}.txt"

    try:
        with open(file_path, "w", encoding="utf-8") as report_file:
            report_file.write(report_text)

        logger.info(f"Report saved: {file_path}")
        return file_path

    except Exception as error:
        logger.error(f"Could not save report: {error}")
        return None


def generate_and_save_report(analysis_result):

    report_text = build_report(analysis_result)
    saved_path  = save_report(report_text)

    return report_text, saved_path