# File: modules/pipeline.py
# The master orchestrator — connects every module

# FIX: Added '.' to look inside the current 'modules' folder for 'file_readers'
from .file_readers.file_loader import load_statement 
from .validator import validate_transactions_batch
from .transformer import (
    enrich_all_transactions,
    group_by_category,
    group_by_month
)
from .bank_analyzer import generate_summary
from .score_calculator import calculate_credit_score
from .report_generator import generate_and_save_report
from .logger import setup_logger

logger = setup_logger("pipeline")

def run_full_analysis(file_path, save_report=True):
    logger.info(f"{'='*60}")
    logger.info(f"PIPELINE START: {file_path}")
    logger.info(f"{'='*60}")

    steps_completed = []
    steps_failed = []

    try:
        logger.info("STEP 1 of 6 — Loading file...")
        raw_transactions = load_statement(file_path)

        if not raw_transactions:
            raise ValueError(f"No transactions loaded from file: {file_path}")

        steps_completed.append("File Loading")
        logger.info(f"STEP 1 DONE — Loaded {len(raw_transactions)} transactions.")

        logger.info("STEP 2 of 6 — Validating data...")
        valid_tx, invalid_tx, val_report = validate_transactions_batch(raw_transactions)

        if not valid_tx:
            raise ValueError("No valid transactions after validation.")

        steps_completed.append("Data Validation")
        logger.info(f"STEP 2 DONE — Valid: {len(valid_tx)}, Invalid: {len(invalid_tx)}.")

        logger.info("STEP 3 of 6 — Enriching data...")
        enriched = enrich_all_transactions(valid_tx)
        by_category = group_by_category(enriched)
        by_month = group_by_month(enriched)

        steps_completed.append("Data Enrichment")
        logger.info("STEP 3 DONE — Data enriched and grouped.")

        logger.info("STEP 4 of 6 — Generating summary...")
        summary = generate_summary(valid_tx)

        if summary.get("status") == "error":
            raise ValueError(f"Summary failed: {summary.get('message')}")

        steps_completed.append("Financial Summary")
        logger.info("STEP 4 DONE — Summary generated.")

        logger.info("STEP 5 of 6 — Calculating credit score...")
        credit = calculate_credit_score(
            summary["total_income"],
            summary["total_expense"],
            summary["balance"]
        )

        steps_completed.append("Credit Scoring")
        logger.info(f"STEP 5 DONE — Score: {credit['score']} ({credit['grade']}).")

        analysis_result = {
            "file": file_path,
            "summary": summary,
            "credit": credit,
            "by_category": by_category,
            "by_month": by_month,
            "validation_report": val_report,
            "enriched_data": enriched,
            "pipeline_status": {
                "completed": steps_completed,
                "failed": steps_failed,
                "success": True
            }
        }

        if save_report:
            logger.info("STEP 6 of 6 — Generating report...")
            report_text, report_path = generate_and_save_report(analysis_result)
            analysis_result["report_text"] = report_text
            analysis_result["report_path"] = report_path
            steps_completed.append("Report Generation")
            logger.info(f"STEP 6 DONE — Report saved: {report_path}")

        logger.info(f"{'='*60}")
        logger.info("PIPELINE COMPLETE — All steps successful.")
        logger.info(f"{'='*60}")

        return analysis_result

    except Exception as error:
        logger.error(f"PIPELINE FAILED at step after {steps_completed}: {error}")
        steps_failed.append(str(error))

        return {
            "pipeline_status": {
                "completed": steps_completed,
                "failed": steps_failed,
                "success": False,
                "error": str(error)
            }
        }