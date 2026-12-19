from typing import Optional
from enum import Enum
from pydantic import BaseModel, Field


class ComplaintCategory(str, Enum):
    BILLING = "Billing"
    TECHNICAL = "Technical"
    DELIVERY = "Delivery"
    PRODUCT_QUALITY = "Product Quality"
    CUSTOMER_SERVICE = "Customer Service"
    OTHER = "Other"


class CaseStatus(str, Enum):
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    RESOLVED = "Resolved"
    ESCALATED = "Escalated"
    CLOSED = "Closed"


class ComplaintCase(BaseModel):
    customer_name: str = Field(description="Full name of the customer")
    email: Optional[str] = Field(default=None, description="Customer email address")
    phone: Optional[str] = Field(default=None, description="Customer phone number")
    complaint_category: ComplaintCategory = Field(description="Category of the complaint")
    issue_description: str = Field(description="Clear and concise description of the issue")
    resolution_provided: Optional[str] = Field(
        default=None, description="Resolution or action taken, if any"
    )
    is_complaint: bool = Field(description="Whether this document represents a formal complaint")
    escalation_required: bool = Field(
        description="Whether the case requires escalation based on severity or prior unresolved issues"
    )
    supporting_document_available: bool = Field(
        description="Whether the customer has provided or referenced supporting documents"
    )
    overall_case_status: CaseStatus = Field(description="Current overall status of the case")


class ProcessedDocument(BaseModel):
    file_name: str
    file_path: str
    raw_text: str
    extracted_case: Optional[ComplaintCase] = None
    customer_email: Optional[str] = None
    case_summary: Optional[str] = None
    processing_status: str = "pending"  # pending | success | partial | failed
    error_message: Optional[str] = None
