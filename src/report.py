import csv
import json
import logging
from pathlib import Path
from src.models import ProcessedDocument

logger = logging.getLogger(__name__)


def save_outputs(doc: ProcessedDocument, output_dir: str) -> None:
    """Persist structured data, customer email, and case summary for one document."""
    base = Path(doc.file_name).stem
    root = Path(output_dir)

    if doc.extracted_case:
        dest = root / "structured_data" / f"{base}.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(
            json.dumps(doc.extracted_case.model_dump(), indent=2, default=str),
            encoding="utf-8",
        )
        logger.info(f"Saved structured data → {dest.name}")

    if doc.customer_email:
        dest = root / "customer_emails" / f"{base}_email.txt"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(doc.customer_email, encoding="utf-8")
        logger.info(f"Saved customer email  → {dest.name}")

    if doc.case_summary:
        dest = root / "case_summaries" / f"{base}_summary.txt"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(doc.case_summary, encoding="utf-8")
        logger.info(f"Saved case summary    → {dest.name}")


_CSV_FIELDS = [
    "file_name",
    "processing_status",
    "customer_name",
    "email",
    "phone",
    "complaint_category",
    "is_complaint",
    "escalation_required",
    "supporting_document_available",
    "overall_case_status",
    "error_message",
]


def generate_final_report(docs: list[ProcessedDocument], output_dir: str) -> None:
    """Write a consolidated CSV report covering all processed documents."""
    report_path = Path(output_dir) / "final_report.csv"
    report_path.parent.mkdir(parents=True, exist_ok=True)

    with open(report_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=_CSV_FIELDS)
        writer.writeheader()

        for doc in docs:
            row: dict = {
                "file_name": doc.file_name,
                "processing_status": doc.processing_status,
                "error_message": doc.error_message or "",
                "customer_name": "",
                "email": "",
                "phone": "",
                "complaint_category": "",
                "is_complaint": "",
                "escalation_required": "",
                "supporting_document_available": "",
                "overall_case_status": "",
            }
            if doc.extracted_case:
                c = doc.extracted_case
                row.update(
                    {
                        "customer_name": c.customer_name,
                        "email": c.email or "",
                        "phone": c.phone or "",
                        "complaint_category": c.complaint_category.value,
                        "is_complaint": c.is_complaint,
                        "escalation_required": c.escalation_required,
                        "supporting_document_available": c.supporting_document_available,
                        "overall_case_status": c.overall_case_status.value,
                    }
                )
            writer.writerow(row)

    logger.info(f"Final report saved → {report_path}")
