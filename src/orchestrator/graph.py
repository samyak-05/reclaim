import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
load_dotenv()

from orchestrator.builder import build_graph
from agents.diagnosis_agent import diagnose_failure
from tools.schemas import TransactionState, CustomerInfo
from tools.payments_api import fetch_payment_failure


def make_state_from_real_payment(payment_id: str) -> TransactionState:
    data = fetch_payment_failure(payment_id)
    raw_message = data["error_description"] or data["error_reason"] or "Unknown payment failure"

    return TransactionState(
        transaction_id=data["transaction_id"],
        customer_id=data["contact"] or "unknown_customer",
        amount=data["amount"],
        currency=data["currency"],
        failure_reason_raw=raw_message,
        customer_info=CustomerInfo(
            name="Unknown",
            email=data["email"] or "unknown@example.com",
            payment_method=data["method"] or "unknown",
            past_failure_count=0,
        ),
    )


if __name__ == "__main__":
    app = build_graph(
        nodes={"diagnose": diagnose_failure},
        edges=[("diagnose", "END")],
        entry_point="diagnose",
    )

    initial_state = make_state_from_real_payment("pay_TUH8uNH4uFw99w")
    final_state = app.invoke(initial_state)

    print("\n--- Final State (Real Razorpay Payment) ---")
    print("Transaction:", initial_state.transaction_id)
    print("Raw failure:", initial_state.failure_reason_raw)
    print("Status:", final_state["status"])
    print("Diagnosis:", final_state["diagnosis_result"])
    print("Confidence:", final_state["confidence_score"])