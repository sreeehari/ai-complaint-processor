"""
AI Customer Complaint Processing System
Entry point – run with:  python main.py
"""

import asyncio
import logging
import sys
from pathlib import Path

from src.config import settings
from src.llm_client import get_llm_client
from src.workflow import process_all_documents
from src.report import save_outputs, generate_final_report


def _setup_logging() -> None:
    fmt = "%(asctime)s [%(levelname)-8s] %(name)s: %(message)s"
    logging.basicConfig(
        level=logging.INFO,
        format=fmt,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("processing.log", mode="w", encoding="utf-8"),
        ],
    )


async def main() -> None:
    _setup_logging()
    logger = logging.getLogger(__name__)

    logger.info("=" * 60)
    logger.info("AI Customer Complaint Processing System")
    logger.info(f"Provider : {settings.LLM_PROVIDER}  |  Model: {settings.LLM_MODEL}")
    logger.info(f"Data dir : {settings.DATA_DIR}")
    logger.info(f"Output   : {settings.OUTPUT_DIR}")
    logger.info("=" * 60)

    # Ensure output directories exist
    for subdir in ("structured_data", "customer_emails", "case_summaries"):
        (Path(settings.OUTPUT_DIR) / subdir).mkdir(parents=True, exist_ok=True)

    # Initialise LLM client
    try:
        llm_client = get_llm_client()
    except ValueError as exc:
        logger.critical(f"LLM initialisation failed: {exc}")
        sys.exit(1)

    # Process all documents
    results = await process_all_documents(llm_client, settings.DATA_DIR)

    if not results:
        logger.warning("No documents were processed.")
        return

    # Persist outputs
    for doc in results:
        save_outputs(doc, settings.OUTPUT_DIR)

    # Generate consolidated CSV report
    generate_final_report(results, settings.OUTPUT_DIR)

    # Print summary
    success = sum(1 for d in results if d.processing_status == "success")
    partial = sum(1 for d in results if d.processing_status == "partial")
    failed  = sum(1 for d in results if d.processing_status == "failed")

    logger.info("=" * 60)
    logger.info(f"PROCESSING COMPLETE")
    logger.info(f"  Total     : {len(results)}")
    logger.info(f"  Success   : {success}")
    logger.info(f"  Partial   : {partial}")
    logger.info(f"  Failed    : {failed}")
    logger.info(f"  Report    : {settings.OUTPUT_DIR}/final_report.csv")
    logger.info("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
