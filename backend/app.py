import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError
from backend.ledger_engine import audit_items

load_dotenv()

app = FastAPI(title="RupeeLedger Vernacular API")

class AuditItem(BaseModel):
    name: str
    qty: float = 1.0
    unit_price: float

class AuditRequest(BaseModel):
    items: list[AuditItem]
    history_prices: dict[str, float] | None = None
    target_language: str = "te-IN"

@app.get("/health")
def health() -> dict:
    return {"status": "ok"}

@app.post("/audit")
def audit_receipt(payload: AuditRequest) -> dict:
    result = audit_items(
        [item.model_dump() for item in payload.items],
        payload.history_prices,
    )
    summary_text = (
        f"Verdict {result['verdict']}. Total {result['computed_total']} rupees. "
        f"Potential savings {result['potential_savings']} rupees."
    )
    translated_summary = summary_text
    api_key = os.getenv("SARVAM_API_KEY")
    if api_key:
        client = SarvamAI(api_subscription_key=api_key, timeout=30.0)
        try:
            res = client.text.translate(
                input=summary_text,
                source_language_code="en-IN",
                target_language_code=payload.target_language,
            )
            translated_summary = getattr(res, "translated_text", summary_text)
        except ApiError as exc:
            translated_summary = f"Translation fallback ({exc.status_code}): {summary_text}"
    return {**result, "summary_en": summary_text, "summary_localized": translated_summary}