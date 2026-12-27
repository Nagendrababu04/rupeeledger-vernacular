
import os
import shutil
import tempfile
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

from backend.ledger_engine import audit_items
from backend.sarvam_client import (
    get_receipt_result,
    parse_receipt,
    transcribe_voice,
    translate_text,
)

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
def health():
    return {"status": "ok"}


@app.post("/audit")
def audit_receipt(payload: AuditRequest):
    result = audit_items(
        [item.model_dump() for item in payload.items],
        payload.history_prices,
    )

    summary_text = (
        f"Verdict {result['verdict']}. "
        f"Total {result['computed_total']} rupees. "
        f"Potential savings {result['potential_savings']} rupees."
    )

    translated_summary = translate_text(
        summary_text,
        payload.target_language,
    )

    return {
        **result,
        "summary_en": summary_text,
        "summary_localized": translated_summary,
    }


@app.post("/audit/receipt-image")
async def audit_receipt_image(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Please upload an image file.",
        )

    suffix = Path(file.filename or "receipt.jpg").suffix or ".jpg"
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix,
        ) as temp_file:
            shutil.copyfileobj(file.file, temp_file)
            temp_path = temp_file.name

        result = parse_receipt(temp_path)

        if result.get("status") == "submitted":
            return {
                "message": "Receipt submitted for processing.",
                **result,
            }

        return {
            "message": "Receipt processing fallback.",
            **result,
        }

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        await file.close()


@app.get("/audit/receipt-image/{job_id}")
def receipt_image_result(job_id: str):
    return get_receipt_result(job_id)


@app.post("/audit/voice-note")
async def audit_voice_note(file: UploadFile = File(...)):
    suffix = Path(file.filename or "voice.wav").suffix or ".wav"
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix,
        ) as temp_file:
            shutil.copyfileobj(file.file, temp_file)
            temp_path = temp_file.name

        result = transcribe_voice(temp_path)

        if result.get("status") != "success":
            return {
                "message": "Voice transcription fallback.",
                **result,
            }

        return {
            "status": "success",
            "transcript": result.get("transcript", ""),
            "message": "Voice note transcribed successfully.",
        }

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        await file.close()
