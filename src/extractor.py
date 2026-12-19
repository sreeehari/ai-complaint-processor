import logging
from src.models import ComplaintCase
from src.llm_client import BaseLLMClient
from src.config import settings

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "You are an expert document analyst specializing in customer complaint processing. "
    "Extract structured information from the given document. "
    "Return ONLY valid JSON — no markdown fences, no explanations."
)

_EXTRACTION_TEMPLATE = """\
Extract structured information from the customer complaint document below and return a JSON object \
with these exact fields:

{{
  "customer_name": "<string> full name of the customer",
  "email": "<string | null> customer email address",
  "phone": "<string | null> customer phone number",
  "complaint_category": "<one of: Billing | Technical | Delivery | Product Quality | Customer Service | Other>",
  "issue_description": "<string> concise description of the core issue",
  "resolution_provided": "<string | null> resolution or action taken, if mentioned",
  "is_complaint": <true | false>,
  "escalation_required": <true | false>,
  "supporting_document_available": <true | false>,
  "overall_case_status": "<one of: Open | In Progress | Resolved | Escalated | Closed>"
}}

DOCUMENT:
{text}

Return ONLY the JSON object, nothing else."""


async def extract_complaint_info(llm_client: BaseLLMClient, text: str) -> ComplaintCase:
    """
    Call the LLM to extract a ComplaintCase from raw document text.
    Retries up to settings.MAX_RETRIES times on JSON parse / validation failure.
    """
    prompt = _EXTRACTION_TEMPLATE.format(text=text[:4000])
    last_error: Exception = RuntimeError("Unknown extraction error")

    for attempt in range(1, settings.MAX_RETRIES + 2):
        try:
            raw = await llm_client.complete_structured(_SYSTEM_PROMPT, prompt)
            return ComplaintCase(**raw)
        except Exception as exc:
            last_error = exc
            logger.warning(f"Extraction attempt {attempt} failed: {exc}")
            if attempt <= settings.MAX_RETRIES:
                # On retry, make the JSON requirement even more explicit
                prompt = (
                    "Return ONLY a raw JSON object — absolutely no markdown, "
                    "no prose, no code fences.\n\n" + prompt
                )

    raise last_error
