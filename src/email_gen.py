import logging
from src.models import ComplaintCase
from src.llm_client import BaseLLMClient

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "You are a professional customer service representative writing response emails. "
    "Be empathetic, clear, and concise. Use only information provided — never invent details."
)

_EMAIL_TEMPLATE = """\
Write a professional customer response email for the following case.

CASE DETAILS:
- Customer Name : {customer_name}
- Complaint Category : {complaint_category}
- Issue Description : {issue_description}
- Resolution Provided : {resolution}
- Current Case Status : {case_status}
- Escalation Required : {escalation}

The email must:
1. Open with a proper salutation addressing the customer by name.
2. Acknowledge their concern with empathy.
3. Briefly summarise the issue (1–2 sentences).
4. State the current resolution or status clearly.
5. Mention next steps or expected timeline if applicable.
6. Close professionally with a name placeholder (e.g., "Customer Support Team").

Do not invent any facts not present in the case details above."""


async def generate_customer_email(
    llm_client: BaseLLMClient, case: ComplaintCase, _raw_text: str = ""
) -> str:
    """Generate a professional customer-facing response email."""
    prompt = _EMAIL_TEMPLATE.format(
        customer_name=case.customer_name,
        complaint_category=case.complaint_category.value,
        issue_description=case.issue_description,
        resolution=case.resolution_provided or "Currently under review",
        case_status=case.overall_case_status.value,
        escalation="Yes" if case.escalation_required else "No",
    )

    try:
        return await llm_client.complete(_SYSTEM_PROMPT, prompt)
    except Exception as exc:
        logger.error(f"Email generation failed for '{case.customer_name}': {exc}")
        raise
