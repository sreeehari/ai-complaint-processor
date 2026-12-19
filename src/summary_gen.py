import logging
from src.models import ComplaintCase
from src.llm_client import BaseLLMClient

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "You are a business analyst writing concise internal case summaries for management review. "
    "Be factual, structured, and actionable. Use only the information provided."
)

_SUMMARY_TEMPLATE = """\
Create a brief internal management case summary for the complaint below.

CASE DETAILS:
- Customer      : {customer_name}
- Category      : {complaint_category}
- Issue         : {issue_description}
- Resolution    : {resolution}
- Status        : {case_status}
- Escalation    : {escalation}
- Supporting Docs: {supporting_docs}

Structure the summary under these five headings (keep each to 1–3 sentences):

CASE OVERVIEW:
KEY ISSUE:
ACTION TAKEN:
CURRENT STATUS:
RECOMMENDED NEXT ACTION:

Do not add any information beyond what is listed above."""


async def generate_case_summary(
    llm_client: BaseLLMClient, case: ComplaintCase, _raw_text: str = ""
) -> str:
    """Generate a concise internal management case summary."""
    prompt = _SUMMARY_TEMPLATE.format(
        customer_name=case.customer_name,
        complaint_category=case.complaint_category.value,
        issue_description=case.issue_description,
        resolution=case.resolution_provided or "No resolution provided yet",
        case_status=case.overall_case_status.value,
        escalation="Yes" if case.escalation_required else "No",
        supporting_docs="Yes" if case.supporting_document_available else "No",
    )

    try:
        return await llm_client.complete(_SYSTEM_PROMPT, prompt)
    except Exception as exc:
        logger.error(f"Summary generation failed for '{case.customer_name}': {exc}")
        raise
