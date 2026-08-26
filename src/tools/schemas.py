from pydantic import BaseModel, Field
from typing import Literal, Optional
from datetime import datetime


class CustomerInfo(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    payment_method: str
    past_failure_count: int = 0


class DiagnosisResult(BaseModel):
    failure_category: Literal[
        "insufficient_funds",
        "expired_card",
        "bank_timeout",
        "invalid_otp",
        "card_declined_by_issuer",
        "network_error",
        "international_card_not_allowed",
        "unknown"
    ]
    reasoning: str
    confidence: float = Field(ge=0.0, le=1.0)


class RecoveryAction(BaseModel):
    action_type: Literal["retry_now", "retry_scheduled", "send_payment_link", "notify_customer", "escalate_human"]
    channel: Optional[Literal["sms", "email", "whatsapp", "in_app"]] = None
    scheduled_for: Optional[datetime] = None
    reasoning: str
    requires_human_approval: bool = False


class GuardrailCheckResult(BaseModel):
    approved: bool
    reason: str
    max_retries_exceeded: bool = False


class TransactionState(BaseModel):
    transaction_id: str
    customer_id: str
    amount: float
    currency: str = "INR"
    failure_reason_raw: str
    failure_reason: Optional[str] = None
    customer_info: CustomerInfo
    diagnosis_result: Optional[DiagnosisResult] = None
    proposed_action: Optional[RecoveryAction] = None
    confidence_score: Optional[float] = None
    status: Literal["pending", "diagnosed", "action_proposed", "approved", "executed", "rejected", "failed"] = "pending"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class RetryPaymentInput(BaseModel):
    transaction_id: str
    payment_method: str


class RetryPaymentOutput(BaseModel):
    success: bool
    new_transaction_id: Optional[str] = None
    message: str


class SendPaymentLinkInput(BaseModel):
    customer_id: str
    amount: float
    channel: Literal["sms", "email", "whatsapp"]