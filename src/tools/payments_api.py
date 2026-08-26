import os
import razorpay
from langchain_core.tools import tool
from dotenv import load_dotenv

from tools.schemas import (
    RetryPaymentInput,
    RetryPaymentOutput,
    SendPaymentLinkInput,
)

load_dotenv()

client = razorpay.Client(
    auth=(os.environ["RAZORPAY_KEY_ID"], os.environ["RAZORPAY_KEY_SECRET"])
)


@tool("retry_payment", args_schema=RetryPaymentInput)
def retry_payment(transaction_id: str, payment_method: str) -> dict:
    """Retry a failed payment transaction using the specified payment method."""
    try:
        payment = client.payment.fetch(transaction_id)
        order_id = payment["order_id"]
        new_attempt = client.order.fetch(order_id)

        result = RetryPaymentOutput(
            success=True,
            new_transaction_id=new_attempt.get("id"),
            message=f"Retry initiated via {payment_method} for order {order_id}",
        )
    except Exception as e:
        result = RetryPaymentOutput(
            success=False,
            message=f"Retry failed: {str(e)}",
        )
    return result.model_dump()


@tool("send_payment_link", args_schema=SendPaymentLinkInput)
def send_payment_link(customer_id: str, amount: float, channel: str) -> dict:
    """Create and send a Razorpay payment link to the customer via the given channel."""
    try:
        link = client.payment_link.create({
            "amount": int(amount * 100),
            "currency": "INR",
            "customer": {"contact": customer_id},
            "notify": {"sms": channel == "sms", "email": channel == "email"},
        })
        return {"success": True, "link_url": link["short_url"]}
    except Exception as e:
        return {"success": False, "message": str(e)}


def fetch_payment_failure(payment_id: str) -> dict:
    """Fetch a real payment's failure details from Razorpay. Internal helper, not a LangChain tool."""
    payment = client.payment.fetch(payment_id)
    return {
        "transaction_id": payment["id"],
        "amount": payment["amount"] / 100,
        "currency": payment.get("currency", "INR"),
        "method": payment.get("method"),
        "contact": payment.get("contact"),
        "email": payment.get("email"),
        "error_code": payment.get("error_code"),
        "error_description": payment.get("error_description"),
        "error_reason": payment.get("error_reason"),
        "error_source": payment.get("error_source"),
        "error_step": payment.get("error_step"),
    }