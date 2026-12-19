import asyncio
import logging
from src.config import settings
from src.models import ProcessedDocument
from src.llm_client import BaseLLMClient
from src import ingestion, extractor, email_gen, summary_gen

logger = logging.getLogger(__name__)


async def process_single_document(
    llm_client: BaseLLMClient, doc_info: dict
) -> ProcessedDocument:
    """
    Full pipeline for one document:
      1. Ingest (read file → raw text)
      2. Structured extraction  (LLM call 1)
      3. Email + Summary generation run in PARALLEL (LLM calls 2 & 3)
    """
    file_name = doc_info["file_name"]
    file_path = doc_info["file_path"]
    logger.info(f"[START] {file_name}")

    doc = ProcessedDocument(file_name=file_name, file_path=file_path, raw_text="")

    # ── Step 1: Ingest ──────────────────────────────────────────────────────
    raw_text = ingestion.ingest_document(file_path)
    if not raw_text or not raw_text.strip():
        doc.processing_status = "failed"
        doc.error_message = "Could not read document or document is empty"
        logger.error(f"[FAIL] {file_name}: {doc.error_message}")
        return doc

    doc.raw_text = raw_text

    # ── Step 2: Structured extraction ───────────────────────────────────────
    try:
        case = await extractor.extract_complaint_info(llm_client, raw_text)
        doc.extracted_case = case
        logger.info(f"[EXTRACTED] {file_name} → {case.customer_name} / {case.complaint_category.value}")
    except Exception as exc:
        doc.processing_status = "failed"
        doc.error_message = f"Extraction failed: {exc}"
        logger.error(f"[FAIL] {file_name}: {doc.error_message}")
        return doc

    # ── Step 3: Email + Summary in parallel ─────────────────────────────────
    try:
        email_task = email_gen.generate_customer_email(llm_client, case)
        summary_task = summary_gen.generate_case_summary(llm_client, case)
        email, summary = await asyncio.gather(email_task, summary_task)
        doc.customer_email = email
        doc.case_summary = summary
        doc.processing_status = "success"
        logger.info(f"[DONE] {file_name}")
    except Exception as exc:
        doc.processing_status = "partial"
        doc.error_message = f"Email/summary generation failed: {exc}"
        logger.warning(f"[PARTIAL] {file_name}: {doc.error_message}")

    return doc


async def process_all_documents(
    llm_client: BaseLLMClient, data_dir: str
) -> list[ProcessedDocument]:
    """
    Discover and process all documents in data_dir with bounded concurrency.
    Returns a list of ProcessedDocument results (success, partial, or failed).
    """
    doc_infos = ingestion.get_documents(data_dir)
    if not doc_infos:
        logger.warning(f"No supported documents found in '{data_dir}'")
        return []

    logger.info(
        f"Processing {len(doc_infos)} document(s) "
        f"(max {settings.MAX_CONCURRENT_DOCS} concurrent)"
    )

    semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_DOCS)

    async def _guarded(doc_info: dict, index: int) -> ProcessedDocument:
        # Stagger requests to avoid API rate limits (e.g. Groq: 30 req/min)
        await asyncio.sleep(index * settings.REQUEST_DELAY_SECONDS)
        async with semaphore:
            return await process_single_document(llm_client, doc_info)

    tasks = [_guarded(d, i) for i, d in enumerate(doc_infos)]
    return list(await asyncio.gather(*tasks))
