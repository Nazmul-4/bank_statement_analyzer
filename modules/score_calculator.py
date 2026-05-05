# File: modules/score_calculator.py

import config
from modules.logger import setup_logger

logger = setup_logger("score_calculator")


def calculate_credit_score(income, expense, balance):

    logger.info(
        f"Calculating credit score — "
        f"Income: {income}, Expense: {expense}, Balance: {balance}"
    )

    score = config.CREDIT_SCORE_MIN

    if income >= 100_000:
        score += 150
    elif income >= 50_000:
        score += 100
    elif income >= 30_000:
        score += 60
    elif income >= 10_000:
        score += 30

    if balance > 0:
        score += 80
    elif balance == 0:
        score += 20
    else:
        score -= 80

    if income > 0:
        expense_ratio = expense / income
        if expense_ratio <= 0.30:
            score += 120
        elif expense_ratio <= 0.50:
            score += 80
        elif expense_ratio <= 0.70:
            score += 40
        elif expense_ratio <= 0.90:
            score -= 20
        else:
            score -= 60

    score = max(config.CREDIT_SCORE_MIN,
                min(score, config.CREDIT_SCORE_MAX))

    if score >= 750:
        grade       = "Excellent"
        description = "Very low risk. Eligible for best loan rates."
        risk_level  = "Low"
    elif score >= 650:
        grade       = "Good"
        description = "Low risk. Eligible for most financial products."
        risk_level  = "Low-Medium"
    elif score >= 550:
        grade       = "Fair"
        description = "Medium risk. Limited financial products available."
        risk_level  = "Medium"
    elif score >= 450:
        grade       = "Poor"
        description = "High risk. Requires collateral for most loans."
        risk_level  = "High"
    else:
        grade       = "Very Poor"
        description = "Very high risk. Most applications will be declined."
        risk_level  = "Very High"

    result = {
        "score":       score,
        "grade":       grade,
        "risk_level":  risk_level,
        "description": description,
    }

    logger.info(f"Credit score: {score} ({grade}) — Risk: {risk_level}")

    return result