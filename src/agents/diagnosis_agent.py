import os
from langchain_groq import ChatGroq
from tools.schemas import TransactionState, DiagnosisResult

llm = ChatGroq(model="openai/gpt-oss-120b", api_key=os.environ["GROQ_API_KEY"])
structured_llm = llm.with_structured_output(DiagnosisResult)


def diagnose_failure(state: TransactionState) -> TransactionState:
    prompt = f"""
You are a payment failure diagnosis agent for a payments company.
A transaction failed with this raw gateway message:
"{state.failure_reason_raw}"

Customer's past failure count: {state.customer_info.past_failure_count}
Payment method used: {state.customer_info.payment_method}

Classify the failure and explain your reasoning.
"""
    result: DiagnosisResult = structured_llm.invoke(prompt)

    state.diagnosis_result = result
    state.failure_reason = result.failure_category
    state.confidence_score = result.confidence
    state.status = "diagnosed"
    return state